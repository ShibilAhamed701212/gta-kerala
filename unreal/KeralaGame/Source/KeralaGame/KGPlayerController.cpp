#include "KGPlayerController.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "KeralaGame.h"
#include "KGCar.h"
#include "KGCharacter.h"
#include "KGLiveView.h"
#include "KGRobot.h"

void AKGPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (IsLocalController())
	{
		Robot = UKGRobot::Make(this);
		LiveView = UKGLiveView::Make(this);
	}
}

void AKGPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(InputComponent);
	if (!Input)
	{
		UE_LOG(LogKerala, Error, TEXT("No keyboard: Config/DefaultInput.ini must name EnhancedInputComponent."));
		return;
	}

	Keys = NewObject<UInputMappingContext>(this, TEXT("Keys"));
	auto MakeAction = [this](const TCHAR* Name, EInputActionValueType Type)
	{
		UInputAction* Action = NewObject<UInputAction>(this, Name);
		Action->ValueType = Type;
		return Action;
	};
	UInputAction* Move = MakeAction(TEXT("Move"), EInputActionValueType::Axis2D);
	UInputAction* Look = MakeAction(TEXT("Look"), EInputActionValueType::Axis2D);
	UInputAction* Run = MakeAction(TEXT("Run"), EInputActionValueType::Boolean);
	UInputAction* Space = MakeAction(TEXT("Space"), EInputActionValueType::Boolean);
	UInputAction* Use = MakeAction(TEXT("Use"), EInputActionValueType::Boolean);
	UInputAction* Reset = MakeAction(TEXT("Reset"), EInputActionValueType::Boolean);

	// A key gives 1 along X. Swizzle turns that into Y, which is forwards, and Negate turns it round.
	auto MapMove = [this, Move](const FKey& Key, bool bForwards, bool bNegative)
	{
		FEnhancedActionKeyMapping& Mapping = Keys->MapKey(Move, Key);
		if (bForwards)
		{
			Mapping.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(Keys));
		}
		if (bNegative)
		{
			Mapping.Modifiers.Add(NewObject<UInputModifierNegate>(Keys));
		}
	};
	MapMove(EKeys::W, true, false);
	MapMove(EKeys::S, true, true);
	MapMove(EKeys::D, false, false);
	MapMove(EKeys::A, false, true);
	MapMove(EKeys::Up, true, false);
	MapMove(EKeys::Down, true, true);
	MapMove(EKeys::Right, false, false);
	MapMove(EKeys::Left, false, true);
	Keys->MapKey(Look, EKeys::Mouse2D);
	Keys->MapKey(Run, EKeys::LeftShift);
	Keys->MapKey(Space, EKeys::SpaceBar);
	Keys->MapKey(Use, EKeys::E);
	Keys->MapKey(Reset, EKeys::R);

	Input->BindAction(Move, ETriggerEvent::Triggered, this, &AKGPlayerController::OnMove);
	Input->BindAction(Move, ETriggerEvent::Completed, this, &AKGPlayerController::OnMove);
	Input->BindAction(Look, ETriggerEvent::Triggered, this, &AKGPlayerController::OnLook);
	Input->BindAction(Run, ETriggerEvent::Triggered, this, &AKGPlayerController::OnRun);
	Input->BindAction(Run, ETriggerEvent::Completed, this, &AKGPlayerController::OnRun);
	Input->BindAction(Space, ETriggerEvent::Started, this, &AKGPlayerController::OnSpace);
	Input->BindAction(Space, ETriggerEvent::Completed, this, &AKGPlayerController::OnSpace);
	Input->BindAction(Use, ETriggerEvent::Started, this, &AKGPlayerController::OnUse);
	Input->BindAction(Reset, ETriggerEvent::Started, this, &AKGPlayerController::OnReset);

	if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
	{
		Subsystem->AddMappingContext(Keys, 0);
	}
}

void AKGPlayerController::OnMove(const FInputActionValue& Value)
{
	PressMove(Value.Get<FVector2D>());
}

void AKGPlayerController::OnLook(const FInputActionValue& Value)
{
	const FVector2D Mouse = Value.Get<FVector2D>() * 2.0;
	AddYawInput(Mouse.X);
	AddPitchInput(Mouse.Y);
	SinceLook = 0.f;
}

void AKGPlayerController::Turn(double Right, double Up)
{
	FRotator Look = GetControlRotation();
	Look.Yaw += Right;
	Look.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch + Up), -80.0, 80.0);
	SetControlRotation(Look);
	SinceLook = 0.f;
}

void AKGPlayerController::OnRun(const FInputActionValue& Value)
{
	PressRun(Value.Get<bool>());
}

void AKGPlayerController::OnSpace(const FInputActionValue& Value)
{
	PressSpace(Value.Get<bool>());
}

void AKGPlayerController::OnUse()
{
	PressUse();
}

void AKGPlayerController::OnReset()
{
	PressReset();
}

void AKGPlayerController::PressRun(bool bHeld)
{
	if (AKGCharacter* Person = GetPawn<AKGCharacter>())
	{
		Person->SetWantsToRun(bHeld);
	}
}

void AKGPlayerController::PressSpace(bool bHeld)
{
	bSpaceHeld = bHeld;
	if (AKGCharacter* Person = GetPawn<AKGCharacter>())
	{
		if (bHeld)
		{
			Person->Jump();
		}
		else
		{
			Person->StopJumping();
		}
	}
}

void AKGPlayerController::PlayerTick(float DeltaTime)
{
	Super::PlayerTick(DeltaTime);
	if (Robot)
	{
		Robot->Tick(*this, DeltaTime);
	}
	if (LiveView)
	{
		LiveView->Tick(*this, DeltaTime);
	}

	SinceLook += DeltaTime;
	SinceDriveSent += DeltaTime;
	if (AKGCharacter* Person = GetPawn<AKGCharacter>())
	{
		const FRotationMatrix Facing(FRotator(0.0, GetControlRotation().Yaw, 0.0));
		Person->AddMovementInput(Facing.GetUnitAxis(EAxis::X), MoveKeys.Y);
		Person->AddMovementInput(Facing.GetUnitAxis(EAxis::Y), MoveKeys.X);
	}
	else if (const AKGCar* Car = GetPawn<AKGCar>())
	{
		if (SinceDriveSent > 1.f / 30.f)
		{
			SinceDriveSent = 0.f;
			ServerDrive(MoveKeys.Y, MoveKeys.X, bSpaceHeld);
		}
		// Swing the view back behind the car once the mouse has been still for a while.
		if (SinceLook > 1.5f && Car->GetSpeedKmh() > 8.f)
		{
			const FRotator Behind(-10.0, Car->GetActorRotation().Yaw, 0.0);
			SetControlRotation(FMath::RInterpTo(GetControlRotation(), Behind, DeltaTime, 2.5f));
		}
	}
}

AKGCar* AKGPlayerController::FindCarInReach() const
{
	const AKGCharacter* Person = GetPawn<AKGCharacter>();
	if (!Person)
	{
		return nullptr;
	}
	AKGCar* Nearest = nullptr;
	double NearestDistance = MAX_dbl;
	for (TActorIterator<AKGCar> It(GetWorld()); It; ++It)
	{
		const double Distance = FVector::DistSquared(It->GetActorLocation(), Person->GetActorLocation());
		if (!It->HasDriver() && Distance < NearestDistance && It->IsInReach(Person->GetActorLocation()))
		{
			Nearest = *It;
			NearestDistance = Distance;
		}
	}
	return Nearest;
}

void AKGPlayerController::ServerUse_Implementation()
{
	if (AKGCar* Current = GetPawn<AKGCar>())
	{
		Current->TryLeave(this);
	}
	else if (AKGCar* Near = FindCarInReach())
	{
		Near->TryEnter(this);
	}
}

void AKGPlayerController::ServerReset_Implementation()
{
	if (AKGCar* Car = GetPawn<AKGCar>())
	{
		Car->PutBackOnWheels();
	}
}

void AKGPlayerController::ServerDrive_Implementation(float Throttle, float Steer, bool bHandbrake)
{
	if (AKGCar* Car = GetPawn<AKGCar>())
	{
		Car->SetDriverInput(Throttle, Steer, bHandbrake);
	}
}

void AKGPlayerController::PawnLeavingGame()
{
	// Unreal removes whatever a leaving player controls. That must be the person, not the car.
	if (AKGCar* Car = GetPawn<AKGCar>())
	{
		Car->RemoveLeavingPlayer(this);
	}
	Super::PawnLeavingGame();
}
