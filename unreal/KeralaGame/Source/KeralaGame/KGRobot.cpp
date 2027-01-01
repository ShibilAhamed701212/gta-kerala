#include "KGRobot.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "HAL/PlatformMisc.h"
#include "KGCar.h"
#include "KGLand.h"
#include "KGPlayerController.h"
#include "KGWorldSubsystem.h"
#include "KeralaGame.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

UKGRobot* UKGRobot::Make(AKGPlayerController* Player)
{
#if !UE_BUILD_SHIPPING
	FString File;
	if (FParse::Value(FCommandLine::Get(), TEXT("KGRobot="), File))
	{
		UKGRobot* Robot = NewObject<UKGRobot>(Player);
		if (FFileHelper::LoadFileToStringArray(Robot->Lines, *File))
		{
			Robot->Lines.RemoveAll([](const FString& Line) { return Line.TrimStartAndEnd().IsEmpty() || Line.StartsWith(TEXT("#")); });
			return Robot;
		}
		UE_LOG(LogKerala, Error, TEXT("Robot: could not read %s"), *File);
	}
#endif
	return nullptr;
}

void UKGRobot::Tick(AKGPlayerController& Player, float DeltaTime)
{
	const APawn* Pawn = Player.GetPawn();
	if (!Pawn)
	{
		return;
	}

	++Frames;
	Slowest = FMath::Max(Slowest, DeltaTime);
	SinceReport += DeltaTime;
	if (SinceReport >= 1.f)
	{
		const FVector Place = Pawn->GetActorLocation() / 100.0;
		UE_LOG(LogKerala, Display, TEXT("Robot: %s at %.1f %.1f %.1f, %.0f km/h, tilt %.0f, %.0f frames a second, slowest %.0f ms"),
			Pawn->IsA<AKGCar>() ? TEXT("car") : TEXT("foot"), Place.X, Place.Y, Place.Z, Pawn->GetVelocity().Size() * 0.036,
			FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp(Pawn->GetActorUpVector().Z, -1.0, 1.0))), Frames / SinceReport, Slowest * 1000.f);
		Frames = 0;
		SinceReport = 0.f;
		Slowest = 0.f;
	}

	if (bFindCar)
	{
		const AKGCar* Nearest = nullptr;
		for (TActorIterator<AKGCar> It(Player.GetWorld()); It; ++It)
		{
			if (!It->HasDriver() && (!Nearest || It->GetDistanceTo(Pawn) < Nearest->GetDistanceTo(Pawn)))
			{
				Nearest = *It;
			}
		}
		if (!Nearest || Player.FindCarInReach())
		{
			UE_LOG(LogKerala, Display, TEXT("Robot: %s"), Nearest ? TEXT("reached a car") : TEXT("there is no free car"));
			bFindCar = false;
			Player.PressMove(FVector2D::ZeroVector);
		}
		else
		{
			Player.SetControlRotation(FRotator(-10.0, (Nearest->GetActorLocation() - Pawn->GetActorLocation()).Rotation().Yaw, 0.0));
			Player.PressMove(FVector2D(0.0, 1.0));
		}
	}

	Wait += DeltaTime;
	while (Lines.IsValidIndex(Next))
	{
		FString Seconds;
		FString Action;
		if (!Lines[Next].TrimStartAndEnd().Split(TEXT(" "), &Seconds, &Action) || Wait < FCString::Atof(*Seconds))
		{
			break;
		}
		Wait = 0.f;
		++Next;
		UE_LOG(LogKerala, Display, TEXT("Robot: %s"), *Action);
		Do(Player, Action);
	}
}

void UKGRobot::Do(AKGPlayerController& Player, const FString& Line)
{
	TArray<FString> Words;
	Line.ParseIntoArrayWS(Words);
	auto Number = [&Words](int32 Index) { return Words.IsValidIndex(Index) ? FCString::Atod(*Words[Index]) : 0.0; };
	const FString Verb = Words.IsEmpty() ? FString() : Words[0];

	if (Verb == TEXT("keys"))
	{
		bFindCar = false;
		Player.PressMove(FVector2D(Number(2), Number(1)));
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
	else if (Verb == TEXT("look"))
	{
		Player.SetControlRotation(FRotator(Number(2), Number(1), 0.0));
	}
	else if (Verb == TEXT("find_car"))
	{
		bFindCar = true;
	}
	else if (Verb == TEXT("go"))
	{
		if (AKGLand* Land = Player.GetWorld()->GetSubsystem<UKGWorldSubsystem>()->GetLand())
		{
			const FVector Place = Land->ToWorld({Number(1), Number(2), FMath::Max(Number(3), Land->GroundHeight(Number(1), Number(2)))});
			Land->Prepare(Place);
			Player.GetPawn()->TeleportTo(Place + FVector(0.0, 0.0, 120.0), Player.GetPawn()->GetActorRotation());
		}
	}
	else if (Verb == TEXT("picture") && Words.Num() > 1)
	{
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("Screenshots/Robot") / Words[1] + TEXT(".png"), true, false);
	}
	else if (Verb == TEXT("quit"))
	{
		FPlatformMisc::RequestExit(false);
	}
	else
	{
		UE_LOG(LogKerala, Error, TEXT("Robot: does not know \"%s\""), *Line);
	}
}
