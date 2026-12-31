#include "KGGameMode.h"
#include "Engine/World.h"
#include "GameFramework/Controller.h"
#include "KGCar.h"
#include "KGCharacter.h"
#include "KGHUD.h"
#include "KGLand.h"
#include "KGPlayerController.h"
#include "KGWorldSubsystem.h"

AKGGameMode::AKGGameMode()
{
	DefaultPawnClass = AKGCharacter::StaticClass();
	PlayerControllerClass = AKGPlayerController::StaticClass();
	HUDClass = AKGHUD::StaticClass();
}

void AKGGameMode::StartPlay()
{
	Super::StartPlay();
	for (const FKGPlacement& Place : GetWorld()->GetSubsystem<UKGWorldSubsystem>()->GetLayout().Cars)
	{
		if (AKGCar* Car = GetWorld()->SpawnActorDeferred<AKGCar>(AKGCar::StaticClass(), Place.Transform, nullptr, nullptr,
			ESpawnActorCollisionHandlingMethod::AlwaysSpawn))
		{
			Car->ModelId = Place.Model;
			Car->FinishSpawning(Place.Transform);
		}
	}
}

void AKGGameMode::RestartPlayer(AController* NewPlayer)
{
	if (!NewPlayer || NewPlayer->IsPendingKillPending())
	{
		return;
	}
	UKGWorldSubsystem* World = GetWorld()->GetSubsystem<UKGWorldSubsystem>();
	const TArray<FTransform>& Spawns = World->GetLayout().Spawns;
	FTransform Place = Spawns.IsEmpty() ? FTransform::Identity : Spawns[NextSpawn++ % Spawns.Num()];
	if (AKGLand* Land = World->GetLand())
	{
		Land->Prepare(Place.GetLocation());
	}
	// The layout gives the point on the ground. The figure's own point is at its middle.
	Place.AddToTranslation(FVector(0.0, 0.0, 95.0));
	RestartPlayerAtTransform(NewPlayer, Place);
}
