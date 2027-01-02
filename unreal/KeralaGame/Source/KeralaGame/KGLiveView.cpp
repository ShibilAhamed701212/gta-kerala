#include "KGLiveView.h"
#include "Async/ParallelFor.h"
#include "Engine/GameEngine.h"
#include "FrameGrabber.h"
#include "HAL/Event.h"
#include "HAL/Runnable.h"
#include "HAL/RunnableThread.h"
#include "Interfaces/IPv4/IPv4Address.h"
#include "Interfaces/IPv4/IPv4Endpoint.h"
#include "KGPlayerController.h"
#include "KeralaGame.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/ScopeLock.h"
#include "Slate/SceneViewport.h"
#include "SocketSubsystem.h"
#include "Sockets.h"

/** Connects to a port on this machine. Null if nobody listens there yet. */
static FSocket* ConnectTo(int32 Port)
{
	ISocketSubsystem* Sockets = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM);
	FSocket* Socket = Sockets->CreateSocket(NAME_Stream, TEXT("KGLive"), false);
	if (Socket && !Socket->Connect(*FIPv4Endpoint(FIPv4Address(127, 0, 0, 1), uint16(Port)).ToInternetAddr()))
	{
		Sockets->DestroySocket(Socket);
		Socket = nullptr;
	}
	if (Socket)
	{
		Socket->SetNoDelay(true);
		int32 Got = 0;
		Socket->SetSendBufferSize(8 * 1024 * 1024, Got);
	}
	return Socket;
}

/**
 * Brightness for each dot, then colour for each two by two dots (NV12, BT.709). The video maker wants it like this anyway,
 * and it is less than half the size, which matters because sending it is the slowest step on a Colab machine.
 */
static void ToVideoColours(const TArray<FColor>& From, FIntPoint Size, TArray<uint8>& To)
{
	To.SetNumUninitialized(Size.X * Size.Y * 3 / 2, EAllowShrinking::No);
	const int32 Strip = 8; // rows done together
	ParallelFor(FMath::DivideAndRoundUp(Size.Y, Strip), [&From, &To, Size, Strip](int32 Index)
	{
		for (int32 Y = Index * Strip; Y < FMath::Min((Index + 1) * Strip, Size.Y); ++Y)
		{
			const FColor* const Row = From.GetData() + Y * Size.X;
			uint8* const Bright = To.GetData() + Y * Size.X;
			for (int32 X = 0; X < Size.X; ++X)
			{
				Bright[X] = uint8((47 * Row[X].R + 157 * Row[X].G + 16 * Row[X].B + 4224) >> 8);
			}
			if (Y % 2)
			{
				continue;
			}
			const FColor* const Below = Row + Size.X;
			uint8* const Colour = To.GetData() + Size.X * (Size.Y + Y / 2);
			for (int32 X = 0; X < Size.X; X += 2)
			{
				const int32 R = Row[X].R + Row[X + 1].R + Below[X].R + Below[X + 1].R;
				const int32 G = Row[X].G + Row[X + 1].G + Below[X].G + Below[X + 1].G;
				const int32 B = Row[X].B + Row[X + 1].B + Below[X].B + Below[X + 1].B;
				Colour[X] = uint8((-26 * R - 86 * G + 112 * B + 131584) >> 10);
				Colour[X + 1] = uint8((112 * R - 102 * G - 10 * B + 131584) >> 10);
			}
		}
	});
}

/** Sends pictures on its own thread, so a slow reader never holds up the game. Only the newest picture waits. */
class FKGFrameSender : public FRunnable
{
public:
	explicit FKGFrameSender(int32 InPort) : Port(InPort), Ready(FPlatformProcess::GetSynchEventFromPool())
	{
		Thread = FRunnableThread::Create(this, TEXT("KGLive"));
	}

	virtual ~FKGFrameSender() override
	{
		delete Thread; // stops it and waits for it
		FPlatformProcess::ReturnSynchEventToPool(Ready);
	}

	/** Width and height must be even. */
	void Send(TArray<FColor>&& Picture, FIntPoint PictureSize)
	{
		{
			FScopeLock Hold(&Lock);
			Newest = MoveTemp(Picture);
			Size = PictureSize;
		}
		Ready->Trigger();
	}

	virtual uint32 Run() override
	{
		FSocket* Socket = nullptr;
		TArray<FColor> Picture;
		TArray<uint8> Video;
		FIntPoint VideoSize;
		while (!bStop)
		{
			Ready->Wait(200);
			Picture.Reset();
			{
				FScopeLock Hold(&Lock);
				Swap(Picture, Newest);
				VideoSize = Size;
			}
			if (Picture.IsEmpty())
			{
				continue;
			}
			if (!Socket && !(Socket = ConnectTo(Port)))
			{
				FPlatformProcess::Sleep(0.5f);
				continue;
			}
			ToVideoColours(Picture, VideoSize, Video);
			const uint8* Data = Video.GetData();
			int32 Left = Video.Num();
			while (Left > 0 && !bStop)
			{
				int32 Sent = 0;
				if (!Socket->Wait(ESocketWaitConditions::WaitForWrite, FTimespan::FromMilliseconds(200)))
				{
					continue;
				}
				if (!Socket->Send(Data, Left, Sent) || Sent <= 0)
				{
					// The reader has gone. Start again with a whole picture once it is back.
					ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->DestroySocket(Socket);
					Socket = nullptr;
					break;
				}
				Data += Sent;
				Left -= Sent;
			}
		}
		if (Socket)
		{
			ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->DestroySocket(Socket);
		}
		return 0;
	}

	virtual void Stop() override
	{
		bStop = true;
		Ready->Trigger();
	}

private:
	int32 Port;
	FEvent* Ready;
	FRunnableThread* Thread = nullptr;
	FCriticalSection Lock;
	TArray<FColor> Newest;
	FIntPoint Size = FIntPoint::ZeroValue;
	std::atomic<bool> bStop = false;
};

UKGLiveView* UKGLiveView::Make(AKGPlayerController* Player)
{
#if !UE_BUILD_SHIPPING
	int32 Port = 0;
	if (FParse::Value(FCommandLine::Get(), TEXT("KGLive="), Port) && Port > 0)
	{
		UKGLiveView* Live = NewObject<UKGLiveView>(Player);
		Live->Port = Port;
		FParse::Value(FCommandLine::Get(), TEXT("KGLivePictures="), Live->PicturesPerSecond);
		Live->PicturesPerSecond = FMath::Clamp(Live->PicturesPerSecond, 1.f, 120.f);
		return Live;
	}
#endif
	return nullptr;
}

void UKGLiveView::Start()
{
	const UGameEngine* Engine = Cast<UGameEngine>(GEngine);
	if (!Engine || !Engine->SceneViewport || Engine->SceneViewport->GetSizeXY().X <= 0)
	{
		return;
	}
	const FIntPoint Size = Engine->SceneViewport->GetSizeXY();
	Grabber = MakeShared<FFrameGrabber>(Engine->SceneViewport.ToSharedRef(), Size);
	Grabber->StartCapturingFrames();
	Sender = MakeShared<FKGFrameSender>(Port);
	UE_LOG(LogKerala, Display, TEXT("Live: sending %d x %d"), Size.X, Size.Y);
}

void UKGLiveView::Tick(AKGPlayerController& Player, float DeltaTime)
{
	if (!Grabber)
	{
		Start();
		return;
	}
	SincePicture += DeltaTime;
	if (SincePicture >= 1.f / PicturesPerSecond)
	{
		// Keep what is left over, so that 40 game pictures a second do not turn into 20 here instead of 30
		SincePicture = FMath::Fmod(SincePicture, 1.f / PicturesPerSecond);
		Grabber->CaptureThisFrame(FFramePayloadPtr());
	}
	TArray<FCapturedFrameData> Pictures = Grabber->GetCapturedFrames();
	if (!Pictures.IsEmpty())
	{
		const FIntPoint Size = Pictures.Last().BufferSize;
		Sender->Send(MoveTemp(Pictures.Last().ColorBuffer), Size);
	}

	SinceTry += DeltaTime;
	if (KeySocket)
	{
		ReadKeys(Player);
	}
	else if (SinceTry > 1.f)
	{
		SinceTry = 0.f;
		KeySocket = ConnectTo(Port + 1);
		if (KeySocket)
		{
			KeySocket->SetNonBlocking(true);
		}
	}
}

void UKGLiveView::ReadKeys(AKGPlayerController& Player)
{
	uint8 Part[2048];
	int32 Read = 0;
	// Recv gives true with nothing read when there is nothing new, and false once the other side has gone.
	bool bOpen = true;
	while ((bOpen = KeySocket->Recv(Part, sizeof(Part), Read)) && Read > 0)
	{
		Unread.Append(Part, Read);
	}
	int32 End;
	while (Unread.Find('\n', End))
	{
		Do(Player, FString::ConstructFromPtrSize(reinterpret_cast<const UTF8CHAR*>(Unread.GetData()), End));
		Unread.RemoveAt(0, End + 1);
	}
	if (!bOpen)
	{
		ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->DestroySocket(KeySocket);
		KeySocket = nullptr;
		Unread.Reset();
		Do(Player, TEXT("release"));
	}
}

void UKGLiveView::Do(AKGPlayerController& Player, const FString& Line)
{
	TArray<FString> Words;
	Line.ParseIntoArrayWS(Words);
	auto Number = [&Words](int32 Index) { return Words.IsValidIndex(Index) ? FMath::Clamp(FCString::Atod(*Words[Index]), -1000.0, 1000.0) : 0.0; };
	const FString Verb = Words.IsEmpty() ? FString() : Words[0];

	if (Verb == TEXT("keys")) // forwards, right
	{
		Player.PressMove(FVector2D(FMath::Clamp(Number(2), -1.0, 1.0), FMath::Clamp(Number(1), -1.0, 1.0)));
	}
	else if (Verb == TEXT("run"))
	{
		Player.PressRun(Number(1) > 0.0);
	}
	else if (Verb == TEXT("space"))
	{
		Player.PressSpace(Number(1) > 0.0);
	}
	else if (Verb == TEXT("use"))
	{
		Player.PressUse();
	}
	else if (Verb == TEXT("reset"))
	{
		Player.PressReset();
	}
	else if (Verb == TEXT("look")) // degrees right, degrees up
	{
		Player.Turn(Number(1), Number(2));
	}
	else if (Verb == TEXT("release"))
	{
		Player.PressMove(FVector2D::ZeroVector);
		Player.PressRun(false);
		Player.PressSpace(false);
	}
}

void UKGLiveView::BeginDestroy()
{
	Sender.Reset();
	if (Grabber)
	{
		Grabber->Shutdown();
		Grabber.Reset();
	}
	if (KeySocket)
	{
		ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->DestroySocket(KeySocket);
		KeySocket = nullptr;
	}
	Super::BeginDestroy();
}
