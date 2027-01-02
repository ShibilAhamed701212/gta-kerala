#include "KGLiveView.h"
#include "Async/ParallelFor.h"
#include "Engine/GameEngine.h"
#include "Framework/Application/SlateApplication.h"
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
#include "RHIGPUReadback.h"
#include "RenderingThread.h"
#include "Slate/SceneViewport.h"
#include "Slate/SlateViewportProvider.h"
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

/**
 * Copies the finished picture from the graphics card without waiting for it. Unreal's own FFrameGrabber makes the game wait
 * for the card each time, which cut 60 pictures a second to 35. Here each copy is picked up one or two pictures later.
 */
class FKGFrameTaker
{
public:
	FKGFrameTaker(FKGFrameSender& InSender, const SWindow* InWindow, float PicturesPerSecond)
		: Sender(InSender), Window(InWindow), Interval(1.0 / PicturesPerSecond)
	{
		for (FCopy& Copy : Copies)
		{
			Copy.Readback = MakeUnique<FRHIGPUTextureReadback>(TEXT("KGLive"));
		}
		Handle = FSlateApplication::Get().GetRenderer()->OnBackBufferReadyToPresent().AddRaw(this, &FKGFrameTaker::OnPicture);
	}

	~FKGFrameTaker()
	{
		if (FSlateApplication::IsInitialized())
		{
			FSlateApplication::Get().GetRenderer()->OnBackBufferReadyToPresent().Remove(Handle);
		}
		FlushRenderingCommands();
	}

private:
	struct FCopy
	{
		TUniquePtr<FRHIGPUTextureReadback> Readback;
		FIntPoint Size;
		EPixelFormat Format = PF_Unknown;
		bool bOnItsWay = false;
	};

	/** On the render thread, once for each picture of the game. */
	void OnPicture(SWindow& InWindow, ISlateViewportProvider& Viewport)
	{
		if (&InWindow != Window)
		{
			return;
		}
		// They come back in the order they were asked for.
		while (Copies[Oldest].bOnItsWay && Copies[Oldest].Readback->IsReady())
		{
			PickUp(Copies[Oldest]);
			Oldest = (Oldest + 1) % UE_ARRAY_COUNT(Copies);
		}

		const double Now = FPlatformTime::Seconds();
		FRHITexture* const Source = Viewport.GetBackBufferResource();
		FCopy& Copy = Copies[Next];
		if (Now < Due || !Source || Copy.bOnItsWay)
		{
			return;
		}
		Due = FMath::Max(Due + Interval, Now - Interval);
		Copy.Size = FIntPoint(Source->GetSizeX() & ~1, Source->GetSizeY() & ~1);
		Copy.Format = Source->GetFormat();
		Copy.bOnItsWay = true;
		FRHICommandListImmediate& Commands = FRHICommandListImmediate::Get();
		Commands.Transition(FRHITransitionInfo(Source, ERHIAccess::Unknown, ERHIAccess::CopySrc));
		Copy.Readback->EnqueueCopy(Commands, Source);
		Commands.Transition(FRHITransitionInfo(Source, ERHIAccess::CopySrc, ERHIAccess::SRVMask));
		Next = (Next + 1) % UE_ARRAY_COUNT(Copies);
	}

	void PickUp(FCopy& Copy)
	{
		Copy.bOnItsWay = false;
		int32 RowLength = 0;
		const uint32* const From = static_cast<const uint32*>(Copy.Readback->Lock(RowLength));
		if (From)
		{
			TArray<FColor> Picture;
			Picture.SetNumUninitialized(Copy.Size.X * Copy.Size.Y);
			const EPixelFormat Format = Copy.Format;
			if (Format != PF_B8G8R8A8 && Format != PF_A2B10G10R10 && !bComplained)
			{
				bComplained = true;
				UE_LOG(LogKerala, Error, TEXT("Live: the colours will be wrong, the picture is stored as %s"), GetPixelFormatString(Format));
			}
			const FIntPoint Size = Copy.Size;
			ParallelFor(Size.Y, [&Picture, From, RowLength, Size, Format](int32 Y)
			{
				const uint32* const Row = From + Y * RowLength;
				FColor* const To = Picture.GetData() + Y * Size.X;
				if (Format == PF_A2B10G10R10)
				{
					for (int32 X = 0; X < Size.X; ++X)
					{
						To[X] = FColor(uint8(Row[X] >> 2), uint8(Row[X] >> 12), uint8(Row[X] >> 22));
					}
				}
				else
				{
					FMemory::Memcpy(To, Row, Size.X * sizeof(FColor));
				}
			});
			Copy.Readback->Unlock();
			Sender.Send(MoveTemp(Picture), Size);
		}
	}

	FKGFrameSender& Sender;
	const SWindow* const Window; // only compared, never used
	const double Interval;
	double Due = 0.0;
	FCopy Copies[4];
	int32 Next = 0;
	int32 Oldest = 0;
	bool bComplained = false;
	FDelegateHandle Handle;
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
	const TSharedPtr<SWindow> Window = Engine->SceneViewport->FindWindow();
	if (!Window)
	{
		return;
	}
	const FIntPoint Size = Engine->SceneViewport->GetSizeXY();
	Sender = MakeShared<FKGFrameSender>(Port);
	Taker = MakeShared<FKGFrameTaker>(*Sender, Window.Get(), PicturesPerSecond);
	UE_LOG(LogKerala, Display, TEXT("Live: sending %d x %d"), Size.X, Size.Y);
}

void UKGLiveView::Tick(AKGPlayerController& Player, float DeltaTime)
{
	if (!Taker)
	{
		Start();
		return;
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
	Taker.Reset(); // before the sender, which it uses
	Sender.Reset();
	if (KeySocket)
	{
		ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->DestroySocket(KeySocket);
		KeySocket = nullptr;
	}
	Super::BeginDestroy();
}
