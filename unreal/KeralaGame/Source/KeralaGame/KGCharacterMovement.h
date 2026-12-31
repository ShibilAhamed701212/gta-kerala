#pragma once

#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "KGCharacterMovement.generated.h"

/**
 * Walking and running that feel instant online. The player's machine moves at once and tells the
 * server which moves were made while running, and the server repeats them and corrects any that differ.
 */
UCLASS()
class UKGCharacterMovement : public UCharacterMovementComponent
{
	GENERATED_BODY()

public:
	UKGCharacterMovement();

	virtual float GetMaxSpeed() const override;
	virtual void UpdateFromCompressedFlags(uint8 Flags) override;
	virtual FNetworkPredictionData_Client* GetPredictionData_Client() const override;

	UPROPERTY(EditDefaultsOnly, Category = "Kerala")
	float RunSpeed = 620.f;

	/** Set by the player's own machine. The server gets it with each move. */
	bool bWantsToRun = false;
};
