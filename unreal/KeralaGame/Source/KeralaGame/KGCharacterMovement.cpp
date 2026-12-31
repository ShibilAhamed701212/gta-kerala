#include "KGCharacterMovement.h"
#include "GameFramework/Character.h"

namespace
{
	class FSavedMove_KG : public FSavedMove_Character
	{
	public:
		using Super = FSavedMove_Character;

		virtual void Clear() override
		{
			Super::Clear();
			bSavedWantsToRun = false;
		}

		virtual uint8 GetCompressedFlags() const override
		{
			return Super::GetCompressedFlags() | (bSavedWantsToRun ? FLAG_Custom_0 : 0);
		}

		virtual bool CanCombineWith(const FSavedMovePtr& NewMove, ACharacter* InCharacter, float MaxDelta) const override
		{
			return bSavedWantsToRun == static_cast<const FSavedMove_KG*>(NewMove.Get())->bSavedWantsToRun
				&& Super::CanCombineWith(NewMove, InCharacter, MaxDelta);
		}

		virtual void SetMoveFor(ACharacter* Character, float InDeltaTime, FVector const& NewAccel, FNetworkPredictionData_Client_Character& ClientData) override
		{
			Super::SetMoveFor(Character, InDeltaTime, NewAccel, ClientData);
			bSavedWantsToRun = CastChecked<UKGCharacterMovement>(Character->GetCharacterMovement())->bWantsToRun;
		}

		virtual void PrepMoveFor(ACharacter* Character) override
		{
			Super::PrepMoveFor(Character);
			CastChecked<UKGCharacterMovement>(Character->GetCharacterMovement())->bWantsToRun = bSavedWantsToRun;
		}

	private:
		bool bSavedWantsToRun = false;
	};

	class FPredictionData_KG : public FNetworkPredictionData_Client_Character
	{
	public:
		explicit FPredictionData_KG(const UCharacterMovementComponent& Movement)
			: FNetworkPredictionData_Client_Character(Movement)
		{
		}

		virtual FSavedMovePtr AllocateNewMove() override
		{
			return FSavedMovePtr(new FSavedMove_KG());
		}
	};
}

UKGCharacterMovement::UKGCharacterMovement()
{
	MaxWalkSpeed = 220.f;
	MaxAcceleration = 1600.f;
	BrakingDecelerationWalking = 1600.f;
	JumpZVelocity = 480.f;
	AirControl = 0.25f;
	bOrientRotationToMovement = true;
	RotationRate = FRotator(0.0, 540.0, 0.0);
	// People must not shove cars about by walking into them.
	bEnablePhysicsInteraction = false;
}

float UKGCharacterMovement::GetMaxSpeed() const
{
	return bWantsToRun && MovementMode == MOVE_Walking ? RunSpeed : Super::GetMaxSpeed();
}

void UKGCharacterMovement::UpdateFromCompressedFlags(uint8 Flags)
{
	Super::UpdateFromCompressedFlags(Flags);
	bWantsToRun = (Flags & FSavedMove_Character::FLAG_Custom_0) != 0;
}

FNetworkPredictionData_Client* UKGCharacterMovement::GetPredictionData_Client() const
{
	if (!ClientPredictionData)
	{
		UKGCharacterMovement* Mutable = const_cast<UKGCharacterMovement*>(this);
		Mutable->ClientPredictionData = new FPredictionData_KG(*this);
	}
	return ClientPredictionData;
}
