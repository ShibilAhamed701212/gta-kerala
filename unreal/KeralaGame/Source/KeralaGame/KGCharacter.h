#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "KGCharacter.generated.h"

class AKGCar;
class UCameraComponent;
class UKGCharacterMovement;
class USpringArmComponent;
class UStaticMesh;
class UStaticMeshComponent;

/** The player on foot. Drawn from simple shapes until the people are imported, see Config/DefaultGame.ini. */
UCLASS(Config = Game)
class AKGCharacter : public ACharacter
{
	GENERATED_BODY()

public:
	AKGCharacter(const FObjectInitializer& ObjectInitializer);

	virtual void Tick(float DeltaTime) override;
	virtual void FellOutOfWorld(const UDamageType& DamageType) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	/** Server only. Null means on foot. */
	void SetCar(AKGCar* NewCar);
	void SetWantsToRun(bool bRun);

protected:
	virtual void BeginPlay() override;

private:
	UFUNCTION()
	void OnRep_Car();

	UStaticMeshComponent* AddPart(UStaticMesh* Mesh, const FVector& Place, const FVector& Size, const FLinearColor& Color);

	UPROPERTY(VisibleAnywhere, Category = "Kerala")
	TObjectPtr<USpringArmComponent> CameraArm;

	UPROPERTY(VisibleAnywhere, Category = "Kerala")
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(ReplicatedUsing = OnRep_Car)
	TObjectPtr<AKGCar> Car;

	/** Puts on one of the People. Returns false when they are not imported yet. */
	bool Dress();

	/** Names from /Game/Kerala/People. Each player gets the next one. */
	UPROPERTY(Config)
	TArray<FString> People;

	/** Which of the People this is. The server chooses, so everyone sees the same person. */
	UPROPERTY(Replicated)
	int32 Who = 0;

	/** Left leg, right leg, left arm, right arm. */
	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> Limbs;

	float Stride = 0.f;

	/** Server only: where this person last stood out of the water. Nobody can swim yet. */
	FVector DryPlace = FVector::ZeroVector;
};
