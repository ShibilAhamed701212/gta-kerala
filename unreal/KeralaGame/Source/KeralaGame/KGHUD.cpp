#include "KGHUD.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "KGCar.h"
#include "KGPlayerController.h"
#include "KGWorldSubsystem.h"

void AKGHUD::DrawHUD()
{
	Super::DrawHUD();
	const AKGPlayerController* Player = Cast<AKGPlayerController>(GetOwningPlayerController());
	UKGWorldSubsystem* World = GetWorld()->GetSubsystem<UKGWorldSubsystem>();
	if (!Player || !World || !Canvas)
	{
		return;
	}

	UFont* Font = GEngine->GetMediumFont();
	const float Bottom = Canvas->ClipY;
	if (!World->GetProblem().IsEmpty())
	{
		DrawText(TEXT("Layout file: ") + World->GetProblem(), FLinearColor::Red, 40.f, 40.f, Font, 1.4f);
	}

	FString Help;
	FString Prompt;
	if (const AKGCar* Car = Player->GetPawn<AKGCar>())
	{
		Help = TEXT("W S: drive and brake    A D: steer    Space: handbrake    E: get out    R: turn the car upright");
		DrawText(FString::Printf(TEXT("%d km/h"), FMath::RoundToInt(Car->GetSpeedKmh())), FLinearColor::White, 40.f, Bottom - 120.f, Font, 2.2f);
	}
	else
	{
		Help = TEXT("W A S D: walk    Shift: run    Space: jump    Mouse: look");
		if (Player->FindCarInReach())
		{
			Prompt = TEXT("E: get in");
		}
	}
	DrawText(Help, FLinearColor(1.f, 1.f, 1.f, 0.8f), 40.f, Bottom - 50.f, Font, 1.1f);
	if (!Prompt.IsEmpty())
	{
		DrawText(Prompt, FLinearColor::Yellow, Canvas->ClipX / 2.f - 50.f, Bottom * 0.65f, Font, 1.8f);
	}
}
