#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "KGCarModel.h"
#include "KGLayout.h"
#include "KGCar.generated.h"

class AKGCharacter;
class AKGPlayerController;
class UBoxComponent;
class UCameraComponent;
class USpringArmComponent;
class UStaticMeshComponent;

/** Where the car is, sent from the server about 30 times a second. */
USTRUCT()
struct FKGCarState
{
	GENERATED_BODY()

	UPROPERTY()
	FVector_NetQuantize10 Location = FVector::ZeroVector;

	UPROPERTY()
	FVector_NetQuantize10 Velocity = FVector::ZeroVector;

	UPROPERTY()
	FQuat Rotation = FQuat::Identity;

	/** Front wheel angle in radians. */
	UPROPERTY()
	float Steer = 0.f;
};

/**
 * A car. The server alone runs the physics: each wheel is a spring and a tyre force pushing on one
 * solid box. Players send their pedals and steering to the server and see the car where it says it is,
 * so nobody can move a car by cheating on their own machine. The price is that a player far from the
 * server feels their steering a moment late.
 */
UCLASS()
class AKGCar : public APawn
{
	GENERATED_BODY()

public:
	AKGCar();

	virtual void Tick(float DeltaTime) override;
	virtual void UnPossessed() override;
	virtual void FellOutOfWorld(const UDamageType& DamageType) override;
	virtual FVector GetVelocity() const override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	// Server only.
	bool TryEnter(AKGPlayerController* Player);
	bool TryLeave(AKGPlayerController* Player);
	void RemoveLeavingPlayer(AKGPlayerController* Player);
	void SetDriverInput(float Throttle, float Steer, bool bHandbrake);
	void PutBackOnWheels();

	bool HasDriver() const { return Driver != nullptr; }
	float GetSpeedKmh() const;

	/** Which model in the layout file this is. Set before the car finishes spawning. */
	UPROPERTY(Replicated)
	FName ModelId;

	/** How close a player must be to the side of the car to get in, and how slow it must be to get out. */
	static constexpr float ReachCm = 180.f;
	static constexpr float LeaveSpeedKmh = 15.f;

	bool IsInReach(const FVector& Place) const;

protected:
	virtual void BeginPlay() override;

private:
	void Build();
	void DriveOnServer(float DeltaTime);

	/** Holds the car still where the ground is not loaded, and lifts it out of deep water. Returns false while it is held. */
	bool KeepOnLand();
	void FollowServer(float DeltaTime);
	void MoveWheels(float DeltaTime);

	/** Looks for the road under a wheel. Returns how far the spring is pushed in, in cm, or 0 in the air. */
	float FindGround(int32 Wheel, FVector& OutPoint, FVector& OutNormal) const;

	UFUNCTION()
	void OnRep_State();

	UPROPERTY(VisibleAnywhere, Category = "Kerala")
	TObjectPtr<UBoxComponent> Body;

	UPROPERTY(VisibleAnywhere, Category = "Kerala")
	TObjectPtr<USpringArmComponent> CameraArm;

	UPROPERTY(VisibleAnywhere, Category = "Kerala")
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> WheelMeshes;

	UPROPERTY(Replicated)
	TObjectPtr<AKGCharacter> Driver;

	UPROPERTY(ReplicatedUsing = OnRep_State)
	FKGCarState State;

	FKGCarSpec Model;
	KGCarModel::FSpec Spec;
	KGCarModel::FInput Input;

	/** Wheel centres at rest, from the middle of the body, in the car's own directions. */
	TArray<FVector> Hubs;
	TArray<bool> bRearWheel;
	FTransform FirstPlace;
	FTransform DryPlace;
	float SteerNow = 0.f;
	float WheelTurn = 0.f;
	double LastInputTime = 0.0;
	double StateTime = 0.0;
	bool bHaveState = false;
};
