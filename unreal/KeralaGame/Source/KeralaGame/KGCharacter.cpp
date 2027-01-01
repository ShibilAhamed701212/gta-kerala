#include "KGCharacter.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/SpringArmComponent.h"
#include "KeralaGame.h"
#include "KGCar.h"
#include "KGCharacterMovement.h"
#include "KGLand.h"
#include "KGWalkAnimation.h"
#include "KGWorldSubsystem.h"
#include "Misc/PackageName.h"
#include "Net/UnrealNetwork.h"

AKGCharacter::AKGCharacter(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer.SetDefaultSubobjectClass<UKGCharacterMovement>(ACharacter::CharacterMovementComponentName))
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(35.f, 88.f);
	bUseControllerRotationYaw = false;
	SetNetCullDistanceSquared(FMath::Square(40000.f));
	SpawnCollisionHandlingMethod = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;

	CameraArm = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraArm"));
	CameraArm->SetupAttachment(GetCapsuleComponent());
	CameraArm->SetRelativeLocation(FVector(0.0, 0.0, 60.0));
	CameraArm->TargetArmLength = 340.f;
	CameraArm->SocketOffset = FVector(0.0, 45.0, 10.0);
	CameraArm->bUsePawnControlRotation = true;

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(CameraArm, USpringArmComponent::SocketName);
}

void AKGCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AKGCharacter, Car);
	DOREPLIFETIME_CONDITION(AKGCharacter, Who, COND_InitialOnly);
}

UStaticMeshComponent* AKGCharacter::AddPart(UStaticMesh* Mesh, const FVector& Place, const FVector& Size, const FLinearColor& Color)
{
	UStaticMeshComponent* Part = NewObject<UStaticMeshComponent>(this);
	Part->SetStaticMesh(Mesh);
	Part->SetupAttachment(GetCapsuleComponent());
	Part->SetRelativeLocation(Place);
	Part->SetRelativeScale3D(Size / 100.0);
	Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetWorld()->GetSubsystem<UKGWorldSubsystem>()->Paint(Part, Color);
	AddInstanceComponent(Part);
	Part->RegisterComponent();
	return Part;
}

void AKGCharacter::BeginPlay()
{
	Super::BeginPlay();

	if (const AGameStateBase* Game = GetWorld()->GetGameState(); Game && HasAuthority())
	{
		Who = FMath::Max(Game->PlayerArray.Num() - 1, 0);
	}
	if (Dress())
	{
		UE_LOG(LogKerala, Log, TEXT("A player is %s"), *People[Who % People.Num()]);
	}
	else if (const UKGWorldSubsystem* Shapes = GetWorld()->GetSubsystem<UKGWorldSubsystem>())
	{
		// White mundu, blue shirt. Heights are from the middle of the figure, which is 176 cm tall.
		const FLinearColor Skin(0.27f, 0.14f, 0.08f);
		const FLinearColor Shirt(0.05f, 0.16f, 0.42f);
		const FLinearColor Mundu(0.8f, 0.78f, 0.7f);
		AddPart(Shapes->Sphere, FVector(0, 0, 74), FVector(22, 20, 27), Skin);
		AddPart(Shapes->Cylinder, FVector(0, 0, 32), FVector(24, 42, 58), Shirt);
		AddPart(Shapes->Cylinder, FVector(0, 0, -20), FVector(28, 40, 48), Mundu);
		Limbs.Add(AddPart(Shapes->Cylinder, FVector(0, -10, -64), FVector(12, 12, 48), Skin));
		Limbs.Add(AddPart(Shapes->Cylinder, FVector(0, 10, -64), FVector(12, 12, 48), Skin));
		Limbs.Add(AddPart(Shapes->Cylinder, FVector(0, -27, 26), FVector(10, 10, 58), Skin));
		Limbs.Add(AddPart(Shapes->Cylinder, FVector(0, 27, 26), FVector(10, 10, 58), Skin));
	}

	// Someone who joins while others are driving gets the car before this runs, so apply it again.
	if (Car)
	{
		OnRep_Car();
	}
}

bool AKGCharacter::Dress()
{
	if (People.IsEmpty())
	{
		return false;
	}
	const FString& Name = People[Who % People.Num()];
	auto Find = [&Name]<typename T>(const TCHAR* End, T*& Out)
	{
		const FString Package = TEXT("/Game/Kerala/People/") + Name + End;
		Out = FPackageName::DoesPackageExist(Package) ? LoadObject<T>(nullptr, *(Package + TEXT(".") + Name + End)) : nullptr;
		return Out != nullptr;
	};
	USkeletalMesh* Figure;
	UAnimSequence* Moves[UKGWalkAnimation::MoveCount];
	if (!Find(TEXT(""), Figure) || !Find(TEXT("_Idle"), Moves[0]) || !Find(TEXT("_Walk"), Moves[1]) || !Find(TEXT("_Run"), Moves[2]))
	{
		return false;
	}
	GetMesh()->SetSkeletalMesh(Figure);
	// The capsule is what bumps into things. The figure would stop the camera of the car its owner sits in.
	GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetMesh()->SetRelativeLocationAndRotation(FVector(0.0, 0.0, -88.0), FRotator(0.0, -90.0, 0.0));
	// The base class noted where the figure stood before this moved it, and smooths online movement around that place.
	CacheInitialMeshOffset(GetMesh()->GetRelativeLocation(), GetMesh()->GetRelativeRotation());
	GetMesh()->SetAnimInstanceClass(UKGWalkAnimation::StaticClass());
	UKGWalkAnimation* Walk = CastChecked<UKGWalkAnimation>(GetMesh()->GetAnimInstance());
	for (int32 Index = 0; Index < UKGWalkAnimation::MoveCount; ++Index)
	{
		Walk->Moves[Index] = Moves[Index];
	}
	return true;
}

void AKGCharacter::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (const AKGLand* Land = GetWorld()->GetSubsystem<UKGWorldSubsystem>()->GetLand(); Land && HasAuthority() && !Car)
	{
		const FVector Feet = GetActorLocation() - FVector(0.0, 0.0, 88.0);
		const double Under = Land->WaterAbove(Feet);
		if (Under > 140.0 && !DryPlace.IsZero())
		{
			GetCharacterMovement()->StopMovementImmediately();
			TeleportTo(DryPlace, GetActorRotation());
		}
		else if (Under < 30.0 && GetCharacterMovement()->IsMovingOnGround())
		{
			DryPlace = GetActorLocation() + FVector(0.0, 0.0, 5.0);
		}
	}
	if (Limbs.Num() == 4)
	{
		const float Speed = GetVelocity().Size2D();
		Stride += Speed * DeltaTime * 0.035f;
		const float Swing = FMath::Sin(Stride) * FMath::Min(Speed / 10.f, 38.f);
		Limbs[0]->SetRelativeRotation(FRotator(Swing, 0.0, 0.0));
		Limbs[1]->SetRelativeRotation(FRotator(-Swing, 0.0, 0.0));
		Limbs[2]->SetRelativeRotation(FRotator(-Swing * 0.7f, 0.0, 0.0));
		Limbs[3]->SetRelativeRotation(FRotator(Swing * 0.7f, 0.0, 0.0));
	}
}

void AKGCharacter::SetWantsToRun(bool bRun)
{
	CastChecked<UKGCharacterMovement>(GetCharacterMovement())->bWantsToRun = bRun;
}

void AKGCharacter::SetCar(AKGCar* NewCar)
{
	check(HasAuthority());
	Car = NewCar;
	OnRep_Car();
	ForceNetUpdate();
}

void AKGCharacter::OnRep_Car()
{
	// The driver stays in the world, unseen inside the car, so the server keeps sending them to everyone.
	const bool bOnFoot = Car == nullptr;
	GetCapsuleComponent()->SetCollisionEnabled(bOnFoot ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	GetCapsuleComponent()->SetVisibility(bOnFoot, true);
	SetWantsToRun(false);

	UCharacterMovementComponent* Movement = GetCharacterMovement();
	Movement->StopMovementImmediately();
	Movement->SetMovementMode(bOnFoot ? MOVE_Falling : MOVE_None);
	Movement->SetComponentTickEnabled(bOnFoot);
}

void AKGCharacter::FellOutOfWorld(const UDamageType& DamageType)
{
	if (HasAuthority())
	{
		UKGWorldSubsystem* World = GetWorld()->GetSubsystem<UKGWorldSubsystem>();
		const TArray<FTransform>& Spawns = World->GetLayout().Spawns;
		const FTransform Spawn = Spawns.IsEmpty() ? FTransform::Identity : Spawns[0];
		if (AKGLand* Land = World->GetLand())
		{
			Land->Prepare(Spawn.GetLocation());
		}
		GetCharacterMovement()->StopMovementImmediately();
		TeleportTo(Spawn.GetLocation() + FVector(0.0, 0.0, 100.0), Spawn.Rotator());
	}
}
