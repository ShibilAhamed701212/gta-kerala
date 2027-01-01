#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "KGPlayerController.generated.h"

class AKGCar;
class UInputAction;
class UInputMappingContext;
class UKGLiveView;
class UKGRobot;
struct FInputActionValue;

/** Keyboard and mouse. The keys are set up here in code, so nothing has to be made in the editor. */
UCLASS()
class AKGPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	virtual void PlayerTick(float DeltaTime) override;

	/** The car a press of the E key would get into, or null. */
	AKGCar* FindCarInReach() const;

	// What the keys do. The test robot and the live view press them too.
	void PressMove(const FVector2D& Direction) { MoveKeys = Direction; }
	void PressRun(bool bHeld);
	void PressSpace(bool bHeld);
	void PressUse() { ServerUse(); }
	void PressReset() { ServerReset(); }
	/** Turns the view by this many degrees. */
	void Turn(double Right, double Up);

protected:
	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;
	virtual void PawnLeavingGame() override;

private:
	void OnMove(const FInputActionValue& Value);
	void OnLook(const FInputActionValue& Value);
	void OnRun(const FInputActionValue& Value);
	void OnSpace(const FInputActionValue& Value);
	void OnUse();
	void OnReset();

	/** Get in or out. The server picks the car itself, so a player cannot name one far away. */
	UFUNCTION(Server, Reliable)
	void ServerUse();

	UFUNCTION(Server, Reliable)
	void ServerReset();

	/** Sent again and again while driving, so a lost one does not matter. */
	UFUNCTION(Server, Unreliable)
	void ServerDrive(float Throttle, float Steer, bool bHandbrake);

	UPROPERTY()
	TObjectPtr<UInputMappingContext> Keys;

	UPROPERTY()
	TObjectPtr<UKGRobot> Robot;

	UPROPERTY()
	TObjectPtr<UKGLiveView> LiveView;

	FVector2D MoveKeys = FVector2D::ZeroVector;
	bool bSpaceHeld = false;
	float SinceDriveSent = 0.f;
	float SinceLook = 0.f;
};
