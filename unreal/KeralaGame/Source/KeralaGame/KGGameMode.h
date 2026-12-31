#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "KGGameMode.generated.h"

/** Runs on the server only: puts players and cars where the layout file says. */
UCLASS()
class AKGGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AKGGameMode();

	virtual void StartPlay() override;
	virtual void RestartPlayer(AController* NewPlayer) override;

private:
	int32 NextSpawn = 0;
};
