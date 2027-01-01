#include "KGCar.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/SpringArmComponent.h"
#include "KeralaGame.h"
#include "KGCharacter.h"
#include "KGLand.h"
#include "KGPlayerController.h"
#include "KGWorldSubsystem.h"
#include "Net/UnrealNetwork.h"

namespace
{
	/** Model files point towards +Y once imported, but a car drives along +X, so they are turned by this much. */
	const FRotator ModelTurn(0.0, -90.0, 0.0);
}

AKGCar::AKGCar()
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = true;
	// FKGCarState does this job, with smoothing made for a car.
	SetReplicateMovement(false);
	SetNetUpdateFrequency(30.f);
	SetMinNetUpdateFrequency(10.f);
	// A car can be seen from much further away than Unreal expects.
	SetNetCullDistanceSquared(FMath::Square(40000.f));
	AutoPossessAI = EAutoPossessAI::Disabled;
	SpawnCollisionHandlingMethod = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

	Body = CreateDefaultSubobject<UBoxComponent>(TEXT("Body"));
	Body->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	// Stops the camera from jumping when it passes behind a car.
	Body->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	SetRootComponent(Body);

	CameraArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraArm"));
	CameraArm->SetupAttachment(Body);
	CameraArm->SetRelativeLocation(FVector(0.0, 0.0, 90.0));
	CameraArm->TargetArmLength = 620.f;
	CameraArm->bUsePawnControlRotation = true;
	CameraArm->bEnableCameraLag = true;
	CameraArm->CameraLagSpeed = 12.f;

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(CameraArm, USpringArmComponent::SocketName);
}

void AKGCar::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME_CONDITION(AKGCar, ModelId, COND_InitialOnly);
	DOREPLIFETIME(AKGCar, Driver);
	DOREPLIFETIME(AKGCar, State);
}

void AKGCar::BeginPlay()
{
	Super::BeginPlay();
	FirstPlace = GetActorTransform();
	Build();
}

void AKGCar::Build()
{
	UKGWorldSubsystem* World = GetWorld()->GetSubsystem<UKGWorldSubsystem>();
	const FKGCarSpec* Found = World->GetLayout().CarModels.Find(ModelId);
	if (!Found)
	{
		UE_LOG(LogKerala, Error, TEXT("No car model \"%s\". Does this machine have the same layout file as the server?"), *ModelId.ToString());
		return;
	}
	Model = *Found;

	Spec.Mass = Model.Mass;
	Spec.TopSpeed = Model.TopSpeedKmh / 3.6;
	Spec.DriveForce = Model.Mass * 4.1;
	Spec.BrakeForce = Model.Mass * 8.9;
	Spec.WheelCount = Model.Wheels.Num();
	Spec.DrivenCount = 0;

	// The body box leaves out the wheels, so that it clears bumps.
	const FVector Min = ModelTurn.RotateVector(Model.Box.Min);
	const FVector Max = ModelTurn.RotateVector(Model.Box.Max);
	const FBox Bounds(FVector::Min(Min, Max), FVector::Max(Min, Max));
	const FBox Solid(FVector(Bounds.Min.X, Bounds.Min.Y, Bounds.Min.Z + 32.0), Bounds.Max);
	const FVector Middle = Solid.GetCenter();
	Body->SetBoxExtent(Solid.GetExtent());

	double Balance = 0.0;
	double Front = -MAX_dbl;
	double Back = MAX_dbl;
	for (const FKGWheelModel& Wheel : Model.Wheels)
	{
		const FVector Hub = ModelTurn.RotateVector(Wheel.Hub) - Middle;
		Hubs.Add(Hub);
		Balance += Hub.X / Model.Wheels.Num();
		Front = FMath::Max(Front, Hub.X);
		Back = FMath::Min(Back, Hub.X);
		Spec.DrivenCount += Wheel.bDriven ? 1 : 0;
	}
	Spec.DrivenCount = FMath::Max(Spec.DrivenCount, 1);
	for (const FVector& Hub : Hubs)
	{
		bRearWheel.Add(Hub.X < (Front + Back) / 2.0);
	}

	auto AddMesh = [this](UStaticMesh* Mesh)
	{
		UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(this);
		Part->SetStaticMesh(Mesh);
		Part->SetupAttachment(Body);
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		AddInstanceComponent(Part);
		return Part;
	};

	UStaticMesh* const ShellMesh = UKGWorldSubsystem::FindModel(Model.Asset);
	if (ShellMesh)
	{
		UStaticMeshComponent* Shell = AddMesh(ShellMesh);
		Shell->SetRelativeLocationAndRotation(-Middle, ModelTurn);
		Shell->RegisterComponent();
	}
	else
	{
		// No model yet: a long box with a smaller box on top.
		const FVector Size = Solid.GetSize();
		const FLinearColor Colour(0.75f, 0.72f, 0.6f);
		UStaticMeshComponent* Lower = AddMesh(World->Cube);
		Lower->SetRelativeLocation(FVector(0.0, 0.0, -Size.Z * 0.22));
		Lower->SetRelativeScale3D(FVector(Size.X, Size.Y, Size.Z * 0.56) / 100.0);
		World->Paint(Lower, Colour);
		Lower->RegisterComponent();
		UStaticMeshComponent* Cabin = AddMesh(World->Cube);
		Cabin->SetRelativeLocation(FVector(-Size.X * 0.05, 0.0, Size.Z * 0.28));
		Cabin->SetRelativeScale3D(FVector(Size.X * 0.5, Size.Y * 0.88, Size.Z * 0.44) / 100.0);
		World->Paint(Cabin, FLinearColor(0.05f, 0.07f, 0.09f));
		Cabin->RegisterComponent();
	}

	for (int32 Index = 0; Index < Hubs.Num(); ++Index)
	{
		UStaticMesh* Mesh = UKGWorldSubsystem::FindModel(Model.Wheels[Index].Asset);
		if (ShellMesh && Model.Wheels[Index].Asset.IsEmpty())
		{
			// This wheel is part of the body's model.
			WheelMeshes.Add(nullptr);
			continue;
		}
		UStaticMeshComponent* Wheel = AddMesh(Mesh ? Mesh : World->Cylinder.Get());
		if (!Mesh)
		{
			const float Across = Model.Wheels[Index].Radius * 2.f / 100.f;
			Wheel->SetRelativeScale3D(FVector(Across, Across, 0.18));
			World->Paint(Wheel, FLinearColor(0.02f, 0.02f, 0.02f));
		}
		// MoveWheels needs to know which of the two kinds this is, because they lie differently.
		Wheel->ComponentTags.Add(Mesh ? TEXT("Imported") : TEXT("Shape"));
		Wheel->SetRelativeLocation(Hubs[Index]);
		Wheel->RegisterComponent();
		WheelMeshes.Add(Wheel);
	}

	if (HasAuthority())
	{
		// The layout gives the point on the road under the car. The actor sits at the middle of the body.
		SetActorLocation(FirstPlace.TransformPosition(Middle) + FVector(0.0, 0.0, 10.0));
		FirstPlace = GetActorTransform();
		DryPlace = FirstPlace;
		Body->SetLinearDamping(0.02f);
		Body->SetAngularDamping(0.6f);
		Body->SetSimulatePhysics(true);
		Body->SetMassOverrideInKg(NAME_None, Model.Mass, true);
		// Low down, and placed so that every wheel carries the same weight, which the springs rely on.
		Body->SetCenterOfMass(FVector(Balance, 0.0, 55.0 - Middle.Z));
	}
}

void AKGCar::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (Hubs.IsEmpty() || DeltaTime <= 0.f)
	{
		return;
	}
	if (HasAuthority())
	{
		if (KeepOnLand())
		{
			DriveOnServer(DeltaTime);
		}
	}
	else
	{
		FollowServer(DeltaTime);
	}
	MoveWheels(DeltaTime);
}

float AKGCar::FindGround(int32 Wheel, FVector& OutPoint, FVector& OutNormal) const
{
	const FTransform& Place = Body->GetComponentTransform();
	const FVector Down = -Place.GetUnitAxis(EAxis::Z);
	const double Up = Spec.TravelUp * 100.0;
	const double Length = Up + Spec.TravelDown * 100.0 + Model.Wheels[Wheel].Radius;
	const FVector Start = Place.TransformPosition(Hubs[Wheel]) - Down * Up;

	FHitResult Hit;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(KGWheel), false, this);
	// Only things that never move count as road, so a car cannot climb on people or other cars.
	if (!GetWorld()->LineTraceSingleByObjectType(Hit, Start, Start + Down * Length, FCollisionObjectQueryParams(ECC_WorldStatic), Params)
		|| Hit.bStartPenetrating)
	{
		return 0.f;
	}
	OutPoint = Hit.ImpactPoint;
	OutNormal = Hit.ImpactNormal;
	return Length - Hit.Distance;
}

bool AKGCar::KeepOnLand()
{
	const AKGLand* Land = GetWorld()->GetSubsystem<UKGWorldSubsystem>()->GetLand();
	if (!Land)
	{
		return true;
	}
	const FVector Place = Body->GetComponentLocation();
	const bool bReady = Land->IsReady(Place);
	if (Body->IsSimulatingPhysics() != bReady)
	{
		Body->SetSimulatePhysics(bReady);
	}
	State.Location = Place;
	State.Rotation = Body->GetComponentQuat();
	if (!bReady)
	{
		State.Velocity = FVector::ZeroVector;
		return false;
	}

	const double Under = Land->WaterAbove(Place);
	if (Under > 30.0)
	{
		SetActorTransform(DryPlace, false, nullptr, ETeleportType::TeleportPhysics);
		Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Body->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	else if (Under < -60.0 && Body->GetUpVector().Z > 0.8 && FVector::DistSquared(Place, DryPlace.GetLocation()) > FMath::Square(800.0))
	{
		FVector Point;
		FVector Normal;
		// Remember a place only while the wheels are on something, so nobody is put back in the air.
		if (FindGround(0, Point, Normal) > 0.f && FindGround(Hubs.Num() - 1, Point, Normal) > 0.f)
		{
			DryPlace = FTransform(FRotator(0.0, GetActorRotation().Yaw, 0.0), Place + FVector(0.0, 0.0, 30.0));
		}
	}
	return true;
}

void AKGCar::DriveOnServer(float DeltaTime)
{
	const double Now = GetWorld()->GetTimeSeconds();
	KGCarModel::FInput Used = Input;
	if (!Driver)
	{
		Used = KGCarModel::FInput();
		Used.bHandbrake = true;
	}
	else if (Now - LastInputTime > 0.5)
	{
		// The driver's connection has gone quiet: let the car roll instead of driving on by itself.
		Used = KGCarModel::FInput();
	}

	const FTransform& Place = Body->GetComponentTransform();
	const FVector Up = Place.GetUnitAxis(EAxis::Z);
	const FVector Forward = Place.GetUnitAxis(EAxis::X);
	const double CarSpeed = FVector::DotProduct(Body->GetPhysicsLinearVelocity(), Forward) / 100.0;

	const double WantedSteer = KGCarModel::SteerAngle(Spec, Used.Steer, CarSpeed);
	SteerNow = FMath::FInterpTo(SteerNow, WantedSteer, DeltaTime, 8.f);

	const FVector Centre = Body->GetCenterOfMass();
	for (int32 Index = 0; Index < Hubs.Num(); ++Index)
	{
		FVector Point;
		FVector Normal;
		const float Compression = FindGround(Index, Point, Normal);
		if (Compression <= 0.f)
		{
			continue;
		}

		const FQuat Steer(Up, Model.Wheels[Index].bSteers ? SteerNow : 0.0);
		const FVector Along = FVector::VectorPlaneProject(Steer.RotateVector(Forward), Normal).GetSafeNormal();
		const FVector Across = FVector::CrossProduct(Normal, Along);
		const FVector Velocity = Body->GetPhysicsLinearVelocityAtPoint(Point) / 100.0;

		KGCarModel::FWheel Wheel;
		Wheel.Compression = Compression / 100.0;
		Wheel.CompressionSpeed = -FVector::DotProduct(Velocity, Up);
		Wheel.ForwardSpeed = FVector::DotProduct(Velocity, Along);
		Wheel.SideSpeed = FVector::DotProduct(Velocity, Across);
		Wheel.bDriven = Model.Wheels[Index].bDriven;
		Wheel.bRear = bRearWheel[Index];
		const KGCarModel::FForce Force = KGCarModel::WheelForce(Spec, Used, Wheel, CarSpeed, DeltaTime);

		// 1 newton is 100 of Unreal's units.
		const FVector Raised = Point + Up * FVector::DotProduct(Centre - Point, Up) * KGCarModel::SideForceLift;
		Body->AddForceAtLocation(Up * Force.Up * 100.0, Point);
		Body->AddForceAtLocation((Along * Force.Forward + Across * Force.Side) * 100.0, Raised);
	}

	State.Location = Place.GetLocation();
	State.Rotation = Place.GetRotation();
	State.Velocity = Body->GetPhysicsLinearVelocity();
	State.Steer = SteerNow;
}

void AKGCar::OnRep_State()
{
	StateTime = FPlatformTime::Seconds();
	bHaveState = true;
}

void AKGCar::FollowServer(float DeltaTime)
{
	if (!bHaveState)
	{
		return;
	}
	// Carry on in a straight line from the last news for up to a quarter of a second, then wait for more.
	const double Age = FMath::Min(FPlatformTime::Seconds() - StateTime, 0.25);
	const FVector Target = State.Location + State.Velocity * Age;
	if (FVector::DistSquared(Target, GetActorLocation()) > FMath::Square(500.0))
	{
		SetActorLocationAndRotation(Target, State.Rotation, false, nullptr, ETeleportType::TeleportPhysics);
	}
	else
	{
		// Moving with the car's speed first keeps it from trailing behind while the error is smoothed away.
		const FVector Moved = GetActorLocation() + State.Velocity * DeltaTime;
		SetActorLocationAndRotation(
			FMath::VInterpTo(Moved, Target, DeltaTime, 10.f),
			FMath::QInterpTo(GetActorQuat(), State.Rotation, DeltaTime, 12.f));
	}
	SteerNow = FMath::FInterpTo(SteerNow, State.Steer, DeltaTime, 12.f);
}

void AKGCar::MoveWheels(float DeltaTime)
{
	if (GetNetMode() == NM_DedicatedServer)
	{
		return;
	}
	const double Speed = FVector::DotProduct(GetVelocity(), GetActorForwardVector());
	WheelTurn = FMath::Fmod(WheelTurn + Speed / Model.Wheels[0].Radius * DeltaTime, UE_TWO_PI);

	for (int32 Index = 0; Index < WheelMeshes.Num(); ++Index)
	{
		if (!WheelMeshes[Index])
		{
			continue;
		}
		FVector Point;
		FVector Normal;
		const float Compression = FindGround(Index, Point, Normal);
		const FVector Hub = Hubs[Index] + FVector(0.0, 0.0, Compression - Spec.TravelDown * 100.0);

		const FQuat Steer(FVector::UpVector, Model.Wheels[Index].bSteers ? SteerNow : 0.0);
		// Rolling forwards takes the top of the wheel forwards, which is a positive turn about the car's right side.
		const FQuat Roll(FVector::RightVector, WheelTurn);
		const FQuat Lie = WheelMeshes[Index]->ComponentHasTag(TEXT("Imported"))
			? ModelTurn.Quaternion()
			: FRotator(0.0, 0.0, 90.0).Quaternion();
		WheelMeshes[Index]->SetRelativeLocationAndRotation(Hub, Steer * Roll * Lie);
	}
}

FVector AKGCar::GetVelocity() const
{
	return HasAuthority() ? Body->GetPhysicsLinearVelocity() : FVector(State.Velocity);
}

float AKGCar::GetSpeedKmh() const
{
	return GetVelocity().Size() * 0.036f;
}

bool AKGCar::IsInReach(const FVector& Place) const
{
	const FVector Local = Body->GetComponentTransform().InverseTransformPositionNoScale(Place);
	const FVector Extent = Body->GetUnscaledBoxExtent();
	return FBox(-Extent, Extent).ComputeSquaredDistanceToPoint(Local) < FMath::Square(ReachCm);
}

void AKGCar::SetDriverInput(float Throttle, float Steer, bool bHandbrake)
{
	// These come from a player's machine, so they may be anything.
	Input.Throttle = FMath::IsFinite(Throttle) ? FMath::Clamp(Throttle, -1.f, 1.f) : 0.f;
	Input.Steer = FMath::IsFinite(Steer) ? FMath::Clamp(Steer, -1.f, 1.f) : 0.f;
	Input.bHandbrake = bHandbrake;
	LastInputTime = GetWorld()->GetTimeSeconds();
}

bool AKGCar::TryEnter(AKGPlayerController* Player)
{
	AKGCharacter* Person = Player->GetPawn<AKGCharacter>();
	if (!HasAuthority() || Driver || !Person || Hubs.IsEmpty() || !IsInReach(Person->GetActorLocation()))
	{
		return false;
	}
	Driver = Person;
	Input = KGCarModel::FInput();
	LastInputTime = GetWorld()->GetTimeSeconds();
	Player->Possess(this);
	Person->SetCar(this);
	Person->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	ForceNetUpdate();
	return true;
}

bool AKGCar::TryLeave(AKGPlayerController* Player)
{
	if (!HasAuthority() || !Driver || Player->GetPawn() != this || GetSpeedKmh() > LeaveSpeedKmh)
	{
		return false;
	}

	// The driver's side first, which is the right in India, then the other sides, then the roof.
	const FVector Extent = Body->GetUnscaledBoxExtent();
	const float Radius = Driver->GetCapsuleComponent()->GetScaledCapsuleRadius();
	const float HalfHeight = Driver->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const double Gap = Radius + 15.0;
	const FVector Sides[] = {
		FVector(0.0, Extent.Y + Gap, 0.0), FVector(0.0, -Extent.Y - Gap, 0.0),
		FVector(-Extent.X - Gap, 0.0, 0.0), FVector(Extent.X + Gap, 0.0, 0.0) };

	FCollisionQueryParams Params(SCENE_QUERY_STAT(KGLeaveCar), false, this);
	Params.AddIgnoredActor(Driver);
	const FVector Middle = GetActorLocation();
	FVector Place = Middle + FVector(0.0, 0.0, Extent.Size() + HalfHeight);
	for (const FVector& Side : Sides)
	{
		const FVector Beside = Body->GetComponentTransform().TransformPositionNoScale(Side);
		FHitResult Wall;
		FHitResult Floor;
		// A wall between the car and the place would put the driver on the wrong side of it.
		if (GetWorld()->LineTraceSingleByChannel(Wall, Middle, Beside, ECC_Pawn, Params)
			|| !GetWorld()->LineTraceSingleByChannel(Floor, Beside + FVector(0.0, 0.0, 50.0), Beside - FVector(0.0, 0.0, 300.0), ECC_Pawn, Params))
		{
			continue;
		}
		const FVector Standing = Floor.ImpactPoint + FVector(0.0, 0.0, HalfHeight + 5.0);
		if (!GetWorld()->OverlapBlockingTestByChannel(Standing, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(Radius, HalfHeight), Params))
		{
			Place = Standing;
			break;
		}
	}

	AKGCharacter* Person = Driver;
	Driver = nullptr;
	Person->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	Person->SetActorLocationAndRotation(Place, FRotator(0.0, GetActorRotation().Yaw, 0.0), false, nullptr, ETeleportType::TeleportPhysics);
	Person->SetCar(nullptr);
	Player->Possess(Person);
	ForceNetUpdate();
	return true;
}

void AKGCar::RemoveLeavingPlayer(AKGPlayerController* Player)
{
	if (Driver)
	{
		Driver->Destroy();
		Driver = nullptr;
	}
	Player->UnPossess();
}

void AKGCar::UnPossessed()
{
	Super::UnPossessed();
	Input = KGCarModel::FInput();
}

void AKGCar::PutBackOnWheels()
{
	if (HasAuthority() && GetSpeedKmh() < LeaveSpeedKmh)
	{
		const FRotator Upright(0.0, GetActorRotation().Yaw, 0.0);
		SetActorLocationAndRotation(GetActorLocation() + FVector(0.0, 0.0, 120.0), Upright, false, nullptr, ETeleportType::TeleportPhysics);
		Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Body->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
}

void AKGCar::FellOutOfWorld(const UDamageType& DamageType)
{
	if (HasAuthority())
	{
		SetActorTransform(FirstPlace, false, nullptr, ETeleportType::TeleportPhysics);
		Body->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Body->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
}
