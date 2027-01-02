#include "KGWorldSubsystem.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PostProcessComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "GameFramework/WorldSettings.h"
#include "KGLand.h"
#include "KeralaGame.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "UObject/ConstructorHelpers.h"

UKGWorldSubsystem::UKGWorldSubsystem()
{
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeFinder(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderFinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereFinder(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> MaterialFinder(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	Cube = CubeFinder.Object;
	Cylinder = CylinderFinder.Object;
	Sphere = SphereFinder.Object;
	ShapeMaterial = MaterialFinder.Object;
}

bool UKGWorldSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

const FKGLayout& UKGWorldSubsystem::GetLayout()
{
	if (!bLoaded)
	{
		bLoaded = true;
		Problem = Layout.Load(FPaths::ProjectContentDir() / TEXT("KeralaData") / LayoutFile);
		if (Problem.IsEmpty())
		{
			UE_LOG(LogKerala, Display, TEXT("Layout \"%s\": %d buildings, %d cars, %d roads"),
				*Layout.Name, Layout.Buildings.Num(), Layout.Cars.Num(), Layout.Roads.Num());
		}
		else
		{
			UE_LOG(LogKerala, Error, TEXT("Layout file: %s"), *Problem);
			// Keep an empty ground rather than half a street.
			Layout = FKGLayout();
		}
	}
	return Layout;
}

UStaticMesh* UKGWorldSubsystem::FindModel(const FString& Path)
{
	if (Path.IsEmpty() || !FPackageName::DoesPackageExist(FPackageName::ObjectPathToPackageName(Path)))
	{
		return nullptr;
	}
	return LoadObject<UStaticMesh>(nullptr, *Path);
}

void UKGWorldSubsystem::Paint(UPrimitiveComponent* Shape, const FLinearColor& Color) const
{
	// Not MakePaint: its patches stay where they are in the world, so they would slide over a moving car.
	UMaterialInstanceDynamic* Material = UMaterialInstanceDynamic::Create(ShapeMaterial, GetTransientPackage());
	Material->SetVectorParameterValue(TEXT("Color"), Color);
	Shape->SetMaterial(0, Material);
}

UMaterialInterface* UKGWorldSubsystem::MakePaint(const FLinearColor& Color, const TCHAR* Surface) const
{
	// Until the surfaces are made Unreal's own shiny paint stands in, which makes sunny roads look white.
	UMaterialInterface* Base = nullptr;
	for (const TCHAR* Name : {Surface, TEXT("Paint")})
	{
		const FString Package = FString(TEXT("/Game/Kerala/")) + Name;
		if (!Base && FPackageName::DoesPackageExist(Package))
		{
			Base = LoadObject<UMaterialInterface>(nullptr, *(Package + TEXT(".") + Name));
		}
	}
	UMaterialInstanceDynamic* Material = UMaterialInstanceDynamic::Create(Base ? Base : ShapeMaterial.Get(), GetTransientPackage());
	Material->SetVectorParameterValue(TEXT("Color"), Color);
	return Material;
}

void UKGWorldSubsystem::AddShape(AActor* Owner, UStaticMesh* Mesh, const FTransform& Transform, const FLinearColor* Color, bool bSolid) const
{
	// Everything is set before RegisterComponent, because a Static component cannot be changed after it.
	UStaticMeshComponent* Shape = NewObject<UStaticMeshComponent>(Owner);
	Shape->SetMobility(EComponentMobility::Static);
	Shape->SetStaticMesh(Mesh);
	Shape->SetupAttachment(Owner->GetRootComponent());
	Shape->SetRelativeTransform(Transform);
	Shape->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
	if (Color)
	{
		Paint(Shape, *Color);
	}
	Owner->AddInstanceComponent(Shape);
	Shape->RegisterComponent();
}

void UKGWorldSubsystem::AddLight(AActor* Owner) const
{
	auto Add = [Owner](USceneComponent* Component)
	{
		Component->SetMobility(EComponentMobility::Movable);
		Component->SetupAttachment(Owner->GetRootComponent());
		Owner->AddInstanceComponent(Component);
	};

	// Late afternoon, with the sun low over the sea side of the town, so that walls and trees throw long shadows.
	UDirectionalLightComponent* Sun = NewObject<UDirectionalLightComponent>(Owner);
	Add(Sun);
	Sun->SetRelativeRotation(FRotator(-27.0, 152.0, 0.0));
	Sun->SetIntensity(10.f);
	Sun->SetUseTemperature(true);
	Sun->SetTemperature(5200.f);
	Sun->SetLightSourceAngle(0.9f);
	Sun->SetAtmosphereSunLight(true);
	Sun->SetVolumetricScatteringIntensity(1.6f);
	// Small things such as grass and wires touch the ground with a shadow too.
	Sun->ContactShadowLength = 0.02f;
	Sun->RegisterComponent();

	USkyAtmosphereComponent* Sky = NewObject<USkyAtmosphereComponent>(Owner);
	Add(Sky);
	Sky->RegisterComponent();

	if (UMaterialInterface* Clouds = LoadObject<UMaterialInterface>(nullptr,
		TEXT("/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst.m_SimpleVolumetricCloud_Inst")))
	{
		UVolumetricCloudComponent* Cloud = NewObject<UVolumetricCloudComponent>(Owner);
		Add(Cloud);
		Cloud->SetMaterial(Clouds);
		Cloud->RegisterComponent();
	}

	USkyLightComponent* SkyLight = NewObject<USkyLightComponent>(Owner);
	Add(SkyLight);
	SkyLight->bRealTimeCapture = true;
	// The open sky fills the shade a little more than it would in life, so that shop fronts away from the sun can be read.
	SkyLight->SetIntensity(1.7f);
	SkyLight->RegisterComponent();

	UExponentialHeightFogComponent* Haze = NewObject<UExponentialHeightFogComponent>(Owner);
	Add(Haze);
	// The damp air of the coast: thin enough to see the hills from the town, thick enough to part near from far.
	Haze->SetFogDensity(Layout.World.IsEmpty() ? 0.012f : 0.007f);
	Haze->SetFogHeightFalloff(0.10f);
	Haze->SetVolumetricFog(true);
	Haze->SetVolumetricFogScatteringDistribution(0.55f);
	Haze->SetVolumetricFogDistance(9000.f);
	Haze->RegisterComponent();

	// The camera: how it takes the light, and the colours of a film instead of a screen.
	UPostProcessComponent* Film = NewObject<UPostProcessComponent>(Owner);
	Add(Film);
	Film->bUnbound = true;
	FPostProcessSettings& Look = Film->Settings;
	auto Set = [](auto& Value, auto To, auto&& Mark) { Value = To; Mark(); };
#define KG_LOOK(Name, Value) Set(Look.Name, Value, [&Look]() { Look.bOverride_##Name = true; })
	KG_LOOK(AutoExposureBias, 0.55f);
	KG_LOOK(AutoExposureMinBrightness, -1.f);
	KG_LOOK(AutoExposureMaxBrightness, 5.f);
	KG_LOOK(AutoExposureSpeedUp, 2.f);
	KG_LOOK(AutoExposureSpeedDown, 1.2f);
	KG_LOOK(BloomIntensity, 0.45f);
	KG_LOOK(VignetteIntensity, 0.3f);
	KG_LOOK(FilmGrainIntensity, 0.12f);
	KG_LOOK(SceneFringeIntensity, 0.12f);
	KG_LOOK(MotionBlurAmount, 0.3f);
	KG_LOOK(LocalExposureHighlightContrastScale, 0.8f);
	KG_LOOK(LocalExposureShadowContrastScale, 0.65f);
	KG_LOOK(LumenSceneLightingQuality, 1.5f);
	KG_LOOK(LumenFinalGatherQuality, 1.5f);
	KG_LOOK(LumenReflectionQuality, 1.5f);
	// Cool shadows against warm light, a little less colour than a game usually has, and deeper darks.
	KG_LOOK(ColorSaturation, FVector4(1.0, 1.0, 1.0, 0.94));
	KG_LOOK(ColorContrast, FVector4(1.0, 1.0, 1.0, 1.03));
	KG_LOOK(ColorGainShadows, FVector4(0.95, 1.0, 1.06, 1.0));
	KG_LOOK(ColorGainHighlights, FVector4(1.05, 1.0, 0.94, 1.0));
#undef KG_LOOK
	Film->RegisterComponent();
}

void UKGWorldSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);

	const FKGLayout& Map = GetLayout();
	InWorld.GetWorldSettings()->KillZ = -5000.f;

	AActor* Street = InWorld.SpawnActor<AActor>();
	USceneComponent* Root = NewObject<USceneComponent>(Street);
	Root->SetMobility(EComponentMobility::Static);
	Street->SetRootComponent(Root);
	Street->AddInstanceComponent(Root);
	Root->RegisterComponent();

	if (InWorld.GetNetMode() != NM_DedicatedServer)
	{
		AddLight(Street);
	}

	if (Map.World.IsEmpty())
	{
		AddStreet(Street);
		return;
	}

	// The sea bed is below zero, so only someone who fell through the ground gets this far down.
	InWorld.GetWorldSettings()->KillZ = -20000.f;
	Land = InWorld.SpawnActor<AKGLand>();
	Problem = Land->Build(Map, FPaths::ProjectContentDir() / TEXT("KeralaData") / Map.World);
	if (!Problem.IsEmpty())
	{
		UE_LOG(LogKerala, Error, TEXT("World files: %s"), *Problem);
		// An empty ground to stand on, with the message on the screen, is better than falling for ever.
		Land->Destroy();
		Land = nullptr;
		Layout = FKGLayout();
		AddStreet(Street);
	}
}

void UKGWorldSubsystem::AddStreet(AActor* Street) const
{
	const FKGLayout& Map = Layout;

	// The simple cube is 100 cm wide with its centre in the middle.
	const FVector2D Size = Map.Ground.GetSize();
	const FVector2D Middle = Map.Ground.GetCenter();
	const FLinearColor Earth(0.16f, 0.13f, 0.08f);
	AddShape(Street, Cube, FTransform(FQuat::Identity, FVector(Middle, -100.0), FVector(Size.X / 100.0, Size.Y / 100.0, 2.0)), &Earth, true);

	// Roads are thin strips laid on the ground, with a disc at each bend. They have no collision of their own.
	const FLinearColor Tar(0.03f, 0.03f, 0.033f);
	for (const FKGRoad& Road : Map.Roads)
	{
		const FVector Raise(0.0, 0.0, 1.0);
		for (int32 Index = 0; Index < Road.Points.Num(); ++Index)
		{
			const FVector To = Road.Points[Index];
			AddShape(Street, Cylinder, FTransform(FQuat::Identity, To + Raise, FVector(Road.Width / 100.0, Road.Width / 100.0, 0.02)), &Tar, false);
			if (Index > 0)
			{
				const FVector Along = To - Road.Points[Index - 1];
				AddShape(Street, Cube, FTransform(Along.Rotation(), To - Along / 2.0 + Raise,
					FVector(Along.Size() / 100.0, Road.Width / 100.0, 0.02)), &Tar, false);
			}
		}
	}

	int32 Missing = 0;
	for (const FKGPlacement& Building : Map.Buildings)
	{
		const FKGBuildingModel& Model = Map.BuildingModels[Building.Model];
		if (UStaticMesh* Mesh = FindModel(Model.Asset))
		{
			AddShape(Street, Mesh, Building.Transform, nullptr, true);
			FString Package;
			FString Name;
			Model.Asset.Split(TEXT("."), &Package, &Name);
			if (UStaticMesh* Glass = FindModel(Package + TEXT("_glass.") + Name + TEXT("_glass")))
			{
				AddShape(Street, Glass, Building.Transform, nullptr, false);
			}
			continue;
		}
		// Not imported yet: a plain box of the right size stands in for it.
		++Missing;
		const FLinearColor Wall(0.55f, 0.5f, 0.42f);
		const FTransform Box(FQuat::Identity, (Model.Box.Min + Model.Box.Max) / 2.0, (Model.Box.Max - Model.Box.Min) / 100.0);
		AddShape(Street, Cube, Box * Building.Transform, &Wall, true);
	}
	if (Missing > 0)
	{
		UE_LOG(LogKerala, Display, TEXT("%d buildings are plain boxes. Run Tools/import_models.py to import the models."), Missing);
	}
}
