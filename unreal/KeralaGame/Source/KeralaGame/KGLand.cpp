#include "KGLand.h"
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Async/ParallelFor.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "IImageWrapper.h"
#include "IImageWrapperModule.h"
#include "KGJson.h"
#include "KGLayout.h"
#include "KGWorldSubsystem.h"
#include "KeralaGame.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Modules/ModuleManager.h"
#include "ProceduralMeshComponent.h"

namespace
{
	// All in metres.
	constexpr double LotSize = 256.0;           // the squares buildings and plants are loaded in
	constexpr double BigThingsWithin = 1100.0;
	constexpr double SmallThingsWithin = 300.0;
	constexpr double AllPlantsWithin = 350.0;
	constexpr double SomePlantsWithin = 1500.0;
	constexpr double SomePlants = 0.35;         // how many of the plants are drawn far away
	constexpr double NearPlantsWithin = 70.0;
	constexpr double RoadsSeenFrom = 2500.0;
	constexpr double WiresSeenFrom = 260.0;
	constexpr int32 RoadPiece = 40;             // road points in one mesh

	FIntPoint SquareOf(const FVector& Place, double Size)
	{
		return FIntPoint(FMath::FloorToInt32(Place.X / Size), FMath::FloorToInt32(Place.Y / Size));
	}

	/** From the nearest of the places to a square, seen from above. */
	double SquareDistance(const FIntPoint& Square, double Size, const TArray<FVector>& Places)
	{
		double Nearest = MAX_dbl;
		for (const FVector& Place : Places)
		{
			const double X = FMath::Max3(Square.X * Size - Place.X, Place.X - (Square.X + 1) * Size, 0.0);
			const double Y = FMath::Max3(Square.Y * Size - Place.Y, Place.Y - (Square.Y + 1) * Size, 0.0);
			Nearest = FMath::Min(Nearest, FMath::Sqrt(X * X + Y * Y));
		}
		return Nearest;
	}

	/** Every square that is within reach of one of the places. */
	TSet<FIntPoint> SquaresWithin(const TArray<FVector>& Places, double Size, double Reach)
	{
		TSet<FIntPoint> Out;
		for (const FVector& Place : Places)
		{
			const FIntPoint From = SquareOf(Place - FVector(Reach, Reach, 0.0), Size);
			const FIntPoint To = SquareOf(Place + FVector(Reach, Reach, 0.0), Size);
			for (int32 Y = From.Y; Y <= To.Y; ++Y)
			{
				for (int32 X = From.X; X <= To.X; ++X)
				{
					if (SquareDistance(FIntPoint(X, Y), Size, Places) < Reach)
					{
						Out.Add(FIntPoint(X, Y));
					}
				}
			}
		}
		return Out;
	}
}

AKGLand::AKGLand()
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = false;
	USceneComponent* Root = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Root->SetMobility(EComponentMobility::Static);
	SetRootComponent(Root);
}

FVector AKGLand::ToWorld(const KGWorld::FVec& Point) const
{
	return FVector(Point.X - Origin.X, Point.Y - Origin.Y, Point.Z) * 100.0;
}

KGWorld::FVec AKGLand::ToMap(const FVector& Place) const
{
	return {Place.X / 100.0 + Origin.X, Place.Y / 100.0 + Origin.Y, Place.Z / 100.0};
}

// ---------------------------------------------------------------- reading the files

FString AKGLand::LoadPictures(const FString& Folder)
{
	IImageWrapperModule& Pictures = FModuleManager::LoadModuleChecked<IImageWrapperModule>(TEXT("ImageWrapper"));
	auto Load = [this, &Folder, &Pictures](const TCHAR* Name, int32 Bits, TArray64<uint8>& Out) -> FString
	{
		TArray64<uint8> File;
		if (!FFileHelper::LoadFileToArray(File, *(Folder / Name)))
		{
			return FString::Printf(TEXT("Could not read %s"), *(Folder / Name));
		}
		const TSharedPtr<IImageWrapper> Picture = Pictures.CreateImageWrapper(EImageFormat::PNG);
		if (!Picture.IsValid() || !Picture->SetCompressed(File.GetData(), File.Num()) || !Picture->GetRaw(ERGBFormat::Gray, Bits, Out))
		{
			return FString::Printf(TEXT("%s is not a picture this game can read"), Name);
		}
		const int32 Width = Picture->GetWidth();
		const int32 Height = Picture->GetHeight();
		if (Ground.Width == 0)
		{
			Ground.Width = Width;
			Ground.Height = Height;
		}
		if (Width != Ground.Width || Height != Ground.Height || Out.Num() != static_cast<int64>(Width) * Height * Bits / 8)
		{
			return FString::Printf(TEXT("%s has the wrong size"), Name);
		}
		return FString();
	};

	FString Problem = Load(TEXT("ground.png"), 16, HeightData);
	if (Problem.IsEmpty())
	{
		Problem = Load(TEXT("water.png"), 16, WaterData);
	}
	if (Problem.IsEmpty())
	{
		Problem = Load(TEXT("kind.png"), 8, KindData);
	}
	Ground.Heights = reinterpret_cast<const uint16*>(HeightData.GetData());
	Ground.Waters = reinterpret_cast<const uint16*>(WaterData.GetData());
	Ground.Kinds = KindData.GetData();
	return Problem;
}

FString AKGLand::LoadRoads(const FString& Folder)
{
	KGJson::FReader Read;
	const KGJson::FJsonPtr Root = Read.Open(Folder / TEXT("roads.json"));
	if (!Root)
	{
		return Read.Problem;
	}
	Ground.Cell = Read.Number(Root, TEXT("cell"));
	Root->TryGetStringArrayField(TEXT("kinds"), KindNames);
	if (KindNames.Num() != KGWorld::Water || Ground.Cell <= 0.0)
	{
		Read.Fail(TEXT("roads.json was made for another version of the game"));
	}

	auto Numbers = [&Read](const TSharedPtr<FJsonValue>& Row, int32 First, double (&Out)[3])
	{
		const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
		if (!Row.IsValid() || !Row->TryGetArray(Values) || Values->Num() != 3)
		{
			Read.Fail(TEXT("roads.json: a point or span needs three values"));
			return;
		}
		for (int32 Index = First; Index < 3; ++Index)
		{
			if (!(*Values)[Index]->TryGetNumber(Out[Index]))
			{
				Read.Fail(TEXT("roads.json: a point or span needs numbers"));
			}
		}
	};

	for (const KGJson::FJsonPtr& Item : Read.Objects(Root, TEXT("roads")))
	{
		KGWorld::FRoad Road;
		Road.Width = Read.Number(Item, TEXT("width"));
		const TArray<TSharedPtr<FJsonValue>>* Rows = nullptr;
		if (Item->TryGetArrayField(TEXT("points"), Rows))
		{
			for (const TSharedPtr<FJsonValue>& Row : *Rows)
			{
				double V[3] = {};
				Numbers(Row, 0, V);
				Road.Points.push_back({V[0], V[1], V[2]});
			}
		}
		const int32 Last = static_cast<int32>(Road.Points.size()) - 1;
		if (Item->TryGetArrayField(TEXT("spans"), Rows))
		{
			for (const TSharedPtr<FJsonValue>& Row : *Rows)
			{
				double V[3] = {};
				Numbers(Row, 1, V);
				if (!Read.Problem.IsEmpty())
				{
					break;
				}
				KGWorld::FSpan Span;
				Span.Type = Row->AsArray()[0]->AsString() == TEXT("tunnel") ? KGWorld::ESpan::Tunnel : KGWorld::ESpan::Bridge;
				Span.From = static_cast<int>(V[1]);
				Span.To = static_cast<int>(V[2]);
				if (Span.From < 0 || Span.To > Last || Span.From >= Span.To)
				{
					Read.Fail(TEXT("roads.json: a bridge or tunnel is not on its road"));
				}
				Road.Spans.push_back(Span);
			}
		}
		if (Last < 1)
		{
			Read.Fail(TEXT("roads.json: a road needs two points"));
		}
		Roads.push_back(MoveTemp(Road));
	}
	return Read.Problem;
}

FString AKGLand::LoadPlants(const FString& Folder)
{
	KGJson::FReader Read;
	const KGJson::FJsonPtr Root = Read.Open(Folder / TEXT("nature.json"));
	if (!Root)
	{
		return Read.Problem;
	}
	TArray<FString> Names;
	const TMap<FString, EKGPlantShape> Shapes = {
		{TEXT("tuft"), EKGPlantShape::Tuft}, {TEXT("bush"), EKGPlantShape::Bush}, {TEXT("palm"), EKGPlantShape::Palm},
		{TEXT("round"), EKGPlantShape::Round}, {TEXT("tall"), EKGPlantShape::Tall}};
	for (const KGJson::FJsonPtr& Item : Read.Objects(Root, TEXT("trees")))
	{
		FKGPlant Plant;
		Plant.Asset = Read.Text(Item, TEXT("asset"));
		const TArray<double> Size = Read.Numbers(Item, TEXT("size"), 3);
		Plant.Size = FVector(Size[0], Size[2], Size[1]);
		if (const EKGPlantShape* Shape = Shapes.Find(Read.Text(Item, TEXT("shape"))))
		{
			Plant.Shape = *Shape;
		}
		Names.Add(Read.Text(Item, TEXT("id")));
		Plants.Add(Plant);
		PlantMeshes.Add(UKGWorldSubsystem::FindModel(Plant.Asset));
	}
	for (const KGJson::FJsonPtr& Item : Read.Objects(Root, TEXT("grows")))
	{
		KGWorld::FGrowth Rule;
		Rule.Ground = KindNames.Find(Read.Text(Item, TEXT("ground")));
		Rule.Tree = Names.Find(Read.Text(Item, TEXT("tree")));
		Rule.PerHectare = Read.Number(Item, TEXT("per_hectare"));
		Rule.From = Read.Number(Item, TEXT("from"));
		Rule.To = Read.Number(Item, TEXT("to"));
		Rule.Rows = Read.Number(Item, TEXT("rows"));
		Rule.InRow = Read.Number(Item, TEXT("in_row"));
		Rule.Within = Read.Number(Item, TEXT("within"));
		if (Rule.Ground == INDEX_NONE || Rule.Tree == INDEX_NONE)
		{
			Read.Fail(TEXT("nature.json: a rule names a plant or ground that does not exist"));
		}
		Growth.push_back(Rule);
	}
	return Read.Problem;
}

// ---------------------------------------------------------------- building it

FString AKGLand::Build(const FKGLayout& Layout, const FString& Folder)
{
	const double Start = FPlatformTime::Seconds();
	Origin = Layout.Origin;
	FString Problem = LoadPictures(Folder);
	if (Problem.IsEmpty())
	{
		Problem = LoadRoads(Folder);
	}
	if (Problem.IsEmpty())
	{
		Problem = LoadPlants(Folder);
	}
	if (!Problem.IsEmpty())
	{
		return Problem;
	}

	KGWorld::MarkFootpaths(Ground, Roads);

	const UKGWorldSubsystem* Shapes = GetWorld()->GetSubsystem<UKGWorldSubsystem>();
	// The same order as KGWorld::EKind. The colours are for when Tools/make_materials.py has not been run.
	const struct { const TCHAR* Surface; FLinearColor Color; } Looks[] = {
		{TEXT("Ground"), FLinearColor(0.30f, 0.25f, 0.16f)},     // under the sea
		{TEXT("Ground"), FLinearColor(0.45f, 0.36f, 0.23f)},     // beach
		{TEXT("Ground"), FLinearColor(0.10f, 0.13f, 0.035f)},   // coconut
		{TEXT("Ground"), FLinearColor(0.27f, 0.17f, 0.105f)},    // town
		{TEXT("Ground"), FLinearColor(0.075f, 0.10f, 0.03f)},   // rubber
		{TEXT("Ground"), FLinearColor(0.13f, 0.21f, 0.04f)},    // paddy
		{TEXT("Ground"), FLinearColor(0.13f, 0.11f, 0.065f)},    // under rivers and lakes
		{TEXT("Ground"), FLinearColor(0.07f, 0.14f, 0.035f)},   // tea
		{TEXT("Ground"), FLinearColor(0.045f, 0.075f, 0.025f)}, // forest
		{TEXT("Ground"), FLinearColor(0.12f, 0.14f, 0.045f)},   // gardens
		{TEXT("Ground"), FLinearColor(0.24f, 0.165f, 0.10f)},    // beside roads
		{TEXT("Water"), FLinearColor(0.02f, 0.13f, 0.17f)},
		{TEXT("Road"), FLinearColor(0.045f, 0.044f, 0.043f)},
		{TEXT("Paint"), FLinearColor(0.8f, 0.8f, 0.76f)},      // lines on the road
		{TEXT("Concrete"), FLinearColor(0.42f, 0.40f, 0.36f)},
		{TEXT("Paving"), FLinearColor(0.30f, 0.26f, 0.23f)},
		{TEXT("Kerb"), FLinearColor(0.5f, 0.48f, 0.43f)},
		{TEXT("Paint"), FLinearColor(0.012f, 0.012f, 0.013f)} };  // wires
	static_assert(UE_ARRAY_COUNT(Looks) == KGWorld::KindCount);
	for (const auto& Look : Looks)
	{
		Paints.Add(Shapes->MakePaint(Look.Color, Look.Surface));
	}
	MakeCover();
	WallPaint = Shapes->MakePaint(FLinearColor(0.55f, 0.5f, 0.42f));
	TrunkPaint = Shapes->MakePaint(FLinearColor(0.13f, 0.09f, 0.05f));
	LeafPaint = Shapes->MakePaint(FLinearColor(0.05f, 0.17f, 0.03f));

	SortBuildings(Layout);
	BuildRoads();
	HangWires(Layout);
	AddWalls();
	bBuilt = true;
	FirstPlace = Layout.Spawns[0].GetLocation();
	Prepare(FirstPlace);
	UE_LOG(LogKerala, Display, TEXT("World: %d by %d heights, %d roads, %d buildings, ready in %.1f s"),
		Ground.Width, Ground.Height, static_cast<int32>(Roads.size()), Layout.Buildings.Num(), FPlatformTime::Seconds() - Start);
	return FString();
}

void AKGLand::MakeCover()
{
	// One dot for each square of ground: how much grass, soil and sand, and how green the grass is. The ground's
	// material reads it, so that one kind of ground runs over into the next instead of ending in a row of squares.
	const FColor Covers[] = {
		FColor(0, 0, 255, 90), FColor(0, 0, 255, 200),      // under the sea, beach
		FColor(215, 60, 0, 130), FColor(70, 225, 0, 120),   // coconut, town
		FColor(200, 90, 0, 80), FColor(255, 10, 0, 245),    // rubber, paddy
		FColor(40, 220, 0, 40), FColor(235, 40, 0, 170),    // under rivers and lakes, tea
		FColor(240, 40, 0, 20), FColor(190, 90, 0, 140),    // forest, gardens
		FColor(70, 230, 0, 90) };                           // beside roads
	static_assert(UE_ARRAY_COUNT(Covers) == KGWorld::Water);
	Cover = UTexture2D::CreateTransient(Ground.Width, Ground.Height, PF_B8G8R8A8, TEXT("KeralaCover"), MakeArrayView(static_cast<const uint8*>(nullptr), 0));
	Cover->SRGB = false;
	Cover->Filter = TF_Bilinear;
	Cover->AddressX = TA_Clamp;
	Cover->AddressY = TA_Clamp;
	FTexture2DMipMap& Mip = Cover->GetPlatformData()->Mips[0];
	FColor* Dots = static_cast<FColor*>(Mip.BulkData.Lock(LOCK_READ_WRITE));
	ParallelFor(Ground.Height, [this, Dots, &Covers](int32 Y)
	{
		for (int32 X = 0; X < Ground.Width; ++X)
		{
			const int Kind = Ground.Kind(X, Y);
			Dots[static_cast<int64>(Y) * Ground.Width + X] = Covers[Kind < KGWorld::Water ? Kind : static_cast<int>(KGWorld::Verge)];
		}
	});
	Mip.BulkData.Unlock();
	Cover->UpdateResource();
	for (int32 Kind = 0; Kind < KGWorld::Water; ++Kind)
	{
		// They only differ in their plain colour, which the real material does not use, so share one.
		Paints[Kind] = Kind == 0 || Paints[0]->GetBaseMaterial()->GetName() != TEXT("Ground") ? Paints[Kind] : Paints[0];
	}
	UMaterialInstanceDynamic* Look = CastChecked<UMaterialInstanceDynamic>(Paints[0]);
	Look->SetTextureParameterValue(TEXT("Cover"), Cover);
	Look->SetVectorParameterValue(TEXT("Map"), FLinearColor(Origin.X, Origin.Y, 1.0 / (Ground.Width * Ground.Cell), 1.0 / (Ground.Height * Ground.Cell)));
}

void AKGLand::SortBuildings(const FKGLayout& Layout)
{
	const UKGWorldSubsystem* Shapes = GetWorld()->GetSubsystem<UKGWorldSubsystem>();
	TMap<FName, int32> Numbers;
	int32 Missing = 0;
	for (const TPair<FName, FKGBuildingModel>& Pair : Layout.BuildingModels)
	{
		const FKGBox& Box = Pair.Value.Box;
		const FVector Size = Box.Max - Box.Min;
		UStaticMesh* Mesh = UKGWorldSubsystem::FindModel(Pair.Value.Asset);
		FKind Kind;
		Kind.bImported = Mesh != nullptr;
		Kind.bSmall = FMath::Min(Size.X, Size.Y) < 100.0;
		if (!Mesh)
		{
			// Not imported yet: a plain box of the right size stands in for it.
			++Missing;
			Kind.Fit = FTransform(FQuat::Identity, (Box.Min + Box.Max) / 2.0, Size / 100.0);
		}
		Numbers.Add(Pair.Key, Kinds.Add(Kind));
		// Asset paths look like /Game/Folder/Name.Name.
		FString Package;
		FString Name;
		const bool bPath = Mesh && Pair.Value.Asset.Split(TEXT("."), &Package, &Name);
		KindGlass.Add(bPath ? UKGWorldSubsystem::FindModel(Package + TEXT("_glass.") + Name + TEXT("_glass")) : nullptr);
		KindMeshes.Add(Mesh ? Mesh : Shapes->Cube.Get());
	}
	for (const FKGPlacement& Building : Layout.Buildings)
	{
		const int32 Number = Numbers[Building.Model];
		const KGWorld::FVec Point = ToMap(Building.Transform.GetLocation());
		TMap<FIntPoint, FLot>& Lots = Kinds[Number].bSmall ? SmallLots : BigLots;
		Lots.FindOrAdd(SquareOf(FVector(Point.X, Point.Y, 0.0), LotSize)).Things.FindOrAdd(Number).Add(Kinds[Number].Fit * Building.Transform);
	}
	if (Missing > 0)
	{
		UE_LOG(LogKerala, Display, TEXT("%d of %d building models are plain boxes. Run Tools/import_models.py to import them."), Missing, Kinds.Num());
	}
}

void AKGLand::BuildRoads()
{
	for (const KGWorld::FRoad& Road : Roads)
	{
		const int32 Last = static_cast<int32>(Road.Points.size()) - 1;
		for (int32 From = 0; From < Last; From += RoadPiece)
		{
			const KGWorld::FVec Corner = Road.Points[From];
			UProceduralMeshComponent* Mesh = AddMesh(KGWorld::BuildRoad(Ground, Road, From, FMath::Min(From + RoadPiece, Last), Corner), ToWorld(Corner), true, false);
			Mesh->SetCullDistance(static_cast<float>(RoadsSeenFrom * 100.0));
		}
	}
}

void AKGLand::HangWires(const FKGLayout& Layout)
{
	// Where the wires sit on the pole, in metres from its foot: across, forwards and up. Tools/make_plants.py makes the pole.
	const FVector Holds[] = { FVector(-0.79, 0.12, 8.49), FVector(0.0, 0.12, 8.49), FVector(0.79, 0.12, 8.49), FVector(-0.54, 0.12, 7.89), FVector(0.54, 0.12, 7.89) };
	constexpr double Longest = 62.0;

	TArray<FTransform> Poles;
	TMap<FIntPoint, TArray<int32>> Near;
	for (const FKGPlacement& Thing : Layout.Buildings)
	{
		if (Thing.Model == TEXT("electric_pole"))
		{
			Near.FindOrAdd(SquareOf(Thing.Transform.GetLocation() / 100.0, Longest)).Add(Poles.Num());
			Poles.Add(Thing.Transform);
		}
	}

	// Each pole takes the nearest pole ahead of its arms and the nearest behind them.
	TSet<FIntPoint> Pairs;
	for (int32 Own = 0; Own < Poles.Num(); ++Own)
	{
		const FVector Place = Poles[Own].GetLocation() / 100.0;
		int32 Best[2] = {INDEX_NONE, INDEX_NONE};
		double Distance[2] = {Longest, Longest};
		const FIntPoint Square = SquareOf(Place, Longest);
		for (int32 Index = 0; Index < 9; ++Index)
		{
			const TArray<int32>* Others = Near.Find(Square + FIntPoint(Index % 3 - 1, Index / 3 - 1));
			if (!Others)
			{
				continue;
			}
			for (const int32 Other : *Others)
			{
				const FVector Way = Poles[Other].GetLocation() / 100.0 - Place;
				const double Ahead = FVector::DotProduct(Way, Poles[Own].GetUnitAxis(EAxis::Y));
				const double Far = Way.Size2D();
				const int32 Half = Ahead > 0.0 ? 1 : 0;
				if (Other != Own && Far > 8.0 && Far < Distance[Half] && FMath::Abs(Ahead) > Far * 0.5)
				{
					Distance[Half] = Far;
					Best[Half] = Other;
				}
			}
		}
		for (const int32 Other : Best)
		{
			if (Other != INDEX_NONE)
			{
				Pairs.Add(FIntPoint(FMath::Min(Own, Other), FMath::Max(Own, Other)));
			}
		}
	}

	struct FBundle
	{
		FVector Corner = FVector::ZeroVector;
		KGWorld::FSurface Wires;
	};
	TMap<FIntPoint, FBundle> Bundles;
	for (const FIntPoint& Pair : Pairs)
	{
		const FTransform& A = Poles[Pair.X];
		const FTransform& B = Poles[Pair.Y];
		FBundle& Bundle = Bundles.FindOrAdd(SquareOf(A.GetLocation() / 100.0, LotSize / 2.0));
		if (Bundle.Wires.Points.empty())
		{
			Bundle.Corner = A.GetLocation();
			Bundle.Wires.Kind = KGWorld::Wire;
		}
		// Two poles may face opposite ways. The wires still run side by side.
		const bool bTurned = FVector::DotProduct(A.GetUnitAxis(EAxis::X), B.GetUnitAxis(EAxis::X)) < 0.0;
		for (int32 Index = 0; Index < UE_ARRAY_COUNT(Holds); ++Index)
		{
			FVector End = Holds[Index];
			End.X *= bTurned ? -1.0 : 1.0;
			const FVector From = (A.TransformPosition(Holds[Index] * 100.0) - Bundle.Corner) / 100.0;
			const FVector To = (B.TransformPosition(End * 100.0) - Bundle.Corner) / 100.0;
			const double Sag = FVector::Dist(From, To) * (0.018 + 0.004 * ((Pair.X * 7 + Index * 3) % 5));
			KGWorld::BuildWire({From.X, From.Y, From.Z}, {To.X, To.Y, To.Z}, Sag, Index < 3 ? 0.009 : 0.014, Bundle.Wires);
		}
	}
	for (const TPair<FIntPoint, FBundle>& Each : Bundles)
	{
		UProceduralMeshComponent* Mesh = AddMesh({Each.Value.Wires}, Each.Value.Corner, false, false);
		Mesh->SetCullDistance(static_cast<float>(WiresSeenFrom * 100.0));
	}
	UE_LOG(LogKerala, Display, TEXT("Wires between %d pairs of %d poles"), Pairs.Num(), Poles.Num());
}

void AKGLand::AddWalls()
{
	// Nobody can walk, drive or fall off the edge of the map.
	const FVector From = ToWorld({0.0, 0.0, 0.0});
	const FVector To = ToWorld({(Ground.Width - 1) * Ground.Cell, (Ground.Height - 1) * Ground.Cell, 0.0});
	const FVector Middle = (From + To) / 2.0;
	const FVector Half = (To - From) / 2.0;
	const FVector Places[] = { FVector(From.X, Middle.Y, 0.0), FVector(To.X, Middle.Y, 0.0), FVector(Middle.X, From.Y, 0.0), FVector(Middle.X, To.Y, 0.0) };
	for (int32 Index = 0; Index < 4; ++Index)
	{
		UBoxComponent* Wall = NewObject<UBoxComponent>(this);
		Wall->SetMobility(EComponentMobility::Static);
		Wall->SetupAttachment(GetRootComponent());
		Wall->SetRelativeLocation(Places[Index]);
		Wall->SetBoxExtent(Index < 2 ? FVector(200.0, Half.Y, 100000.0) : FVector(Half.X, 200.0, 100000.0));
		Wall->SetCollisionProfileName(TEXT("BlockAll"));
		Wall->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
		AddInstanceComponent(Wall);
		Wall->RegisterComponent();
	}
}

UProceduralMeshComponent* AKGLand::AddMesh(const std::vector<KGWorld::FSurface>& Surfaces, const FVector& Place, bool bSolid, bool bInBackground)
{
	// Static, because the network code treats people who stand on something movable in another way.
	UProceduralMeshComponent* Mesh = NewObject<UProceduralMeshComponent>(this);
	Mesh->SetMobility(EComponentMobility::Static);
	Mesh->SetupAttachment(GetRootComponent());
	Mesh->SetRelativeLocation(Place);
	Mesh->bUseAsyncCooking = bInBackground;
	Mesh->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
	AddInstanceComponent(Mesh);
	Mesh->RegisterComponent();

	TArray<FVector> Points;
	TArray<FVector> Normals;
	TArray<int32> Corners;
	TArray<FVector2D> Coords;
	TArray<FVector2D> Halves;
	for (int32 Section = 0; Section < static_cast<int32>(Surfaces.size()); ++Section)
	{
		const KGWorld::FSurface& Surface = Surfaces[Section];
		Points.Reset(static_cast<int32>(Surface.Points.size()));
		Normals.Reset(static_cast<int32>(Surface.Points.size()));
		for (size_t Index = 0; Index < Surface.Points.size(); ++Index)
		{
			const KGWorld::FVec& P = Surface.Points[Index];
			const KGWorld::FVec& N = Surface.Normals[Index];
			Points.Add(FVector(P.X, P.Y, P.Z) * 100.0);
			Normals.Add(FVector(N.X, N.Y, N.Z));
		}
		Coords.Reset();
		Halves.Reset();
		for (const KGWorld::FVec& Where : Surface.Coords)
		{
			Coords.Add(FVector2D(Where.X, Where.Y));
			Halves.Add(FVector2D(Where.Z, 0.0));
		}
		Corners.Reset(static_cast<int32>(Surface.Corners.size()));
		Corners.Append(Surface.Corners.data(), static_cast<int32>(Surface.Corners.size()));
		const bool bSectionSolid = bSolid && Surface.Kind != KGWorld::Water && Surface.Kind != KGWorld::Paint;
		Mesh->CreateMeshSection_LinearColor(Section, Points, Corners, Normals, Coords, Halves, TArray<FVector2D>(), TArray<FVector2D>(), TArray<FLinearColor>(), TArray<FProcMeshTangent>(), bSectionSolid);
		Mesh->SetMaterial(Section, Paints[Surface.Kind]);
	}
	return Mesh;
}

UInstancedStaticMeshComponent* AKGLand::AddInstances(UStaticMesh* Mesh, const TArray<FTransform>& Places, UMaterialInterface* Paint, bool bSolid, double SeenFrom)
{
	UInstancedStaticMeshComponent* Part = NewObject<UInstancedStaticMeshComponent>(this);
	Part->SetMobility(EComponentMobility::Static);
	Part->SetStaticMesh(Mesh);
	Part->SetupAttachment(GetRootComponent());
	Part->SetCollisionProfileName(bSolid ? TEXT("BlockAll") : TEXT("NoCollision"));
	Part->SetCullDistances(0, static_cast<int32>(SeenFrom * 100.0));
	if (Paint)
	{
		Part->SetMaterial(0, Paint);
	}
	// Filled before it is registered, so its solid shapes are made once.
	Part->AddInstances(Places, false);
	Part->RegisterComponent();
	return Part;
}

// ---------------------------------------------------------------- keeping up with the players

TArray<FVector> AKGLand::FindViewers() const
{
	TArray<FVector> Out;
	auto Add = [this, &Out](const FVector& Place)
	{
		const KGWorld::FVec Point = ToMap(Place);
		Out.Add(FVector(Point.X, Point.Y, Point.Z));
	};
	for (FConstPlayerControllerIterator It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
	{
		if (const APlayerController* Player = It->Get())
		{
			if (const APawn* Pawn = Player->GetPawn())
			{
				Add(Pawn->GetActorLocation());
			}
		}
	}
	if (Out.IsEmpty())
	{
		Add(FirstPlace);
	}
	return Out;
}

void AKGLand::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (bBuilt)
	{
		Update(FindViewers(), false);
	}
}

void AKGLand::Prepare(const FVector& Place)
{
	if (!bBuilt)
	{
		return;
	}
	const KGWorld::FVec Point = ToMap(Place);
	TArray<FVector> Places = FindViewers();
	Places.Add(FVector(Point.X, Point.Y, Point.Z));
	Update(Places, true);
}

void AKGLand::Update(const TArray<FVector>& Places, bool bNow)
{
	UpdateGround(Places, bNow);
	UpdateBuildings(Places, bNow);
	UpdatePlants(Places, bNow);
}

void AKGLand::AddPatch(const KGWorld::FPatch& Patch, bool bNow)
{
	const double Size = Patch.Size(Ground);
	const bool bSolid = Patch.Level == 0;
	FKGGroundPatch& Added = Patches.AddDefaulted_GetRef();
	Added.Patch = Patch;
	Added.Mesh = AddMesh(KGWorld::BuildPatch(Ground, Patch), ToWorld({Patch.X * Size, Patch.Y * Size, 0.0}), bSolid, !bNow);
	Added.SolidAt = bNow ? 0.0 : GetWorld()->GetTimeSeconds() + 1.0;
}

void AKGLand::UpdateGround(const TArray<FVector>& Places, bool bNow)
{
	const double Now = GetWorld()->GetTimeSeconds();
	bool bWait = !bNow && Now < NextUpdate;
	for (const FVector& Place : Places)
	{
		// Someone was moved to a place with no fine ground yet.
		bWait &= Patches.ContainsByPredicate([this, &Place](const FKGGroundPatch& Have)
		{
			return Have.Patch.Level == 0 && KGWorld::PatchDistance(Ground, Have.Patch, {Place.X, Place.Y, 0.0}) <= 0.0;
		});
	}
	if (bWait)
	{
		return;
	}

	std::vector<KGWorld::FVec> Viewers;
	for (const FVector& Place : Places)
	{
		Viewers.push_back({Place.X, Place.Y, Place.Z});
	}
	std::vector<KGWorld::FPatch> Wanted;
	KGWorld::SelectPatches(Ground, Viewers, Wanted);

	TArray<KGWorld::FPatch> Missing;
	for (const KGWorld::FPatch& Patch : Wanted)
	{
		if (!Patches.ContainsByPredicate([&Patch](const FKGGroundPatch& Have) { return Have.Patch == Patch; }))
		{
			Missing.Add(Patch);
		}
	}
	auto Distance = [this, &Viewers](const KGWorld::FPatch& Patch)
	{
		double Nearest = MAX_dbl;
		for (const KGWorld::FVec& Viewer : Viewers)
		{
			Nearest = FMath::Min(Nearest, KGWorld::PatchDistance(Ground, Patch, Viewer));
		}
		return Nearest;
	};
	Missing.Sort([&Distance](const KGWorld::FPatch& A, const KGWorld::FPatch& B) { return Distance(A) < Distance(B); });

	int32 Made = 0;
	for (const KGWorld::FPatch& Patch : Missing)
	{
		// Someone is about to stand on it, so it cannot wait.
		const bool bUrgent = Patch.Level == 0 && Distance(Patch) < 20.0;
		if (bNow || bUrgent || Made < 2)
		{
			AddPatch(Patch, bNow || bUrgent);
			++Made;
		}
	}

	// Take away what is no longer wanted, but only where the new ground is already there.
	for (int32 Index = Patches.Num() - 1; Index >= 0; --Index)
	{
		const KGWorld::FPatch Old = Patches[Index].Patch;
		bool bWanted = false;
		bool bCovered = true;
		for (const KGWorld::FPatch& Patch : Wanted)
		{
			bWanted |= Patch == Old;
			if (!bWanted && Patch.Overlaps(Old))
			{
				bCovered &= Patches.ContainsByPredicate([&Patch](const FKGGroundPatch& Have) { return Have.Patch == Patch; });
			}
		}
		if (!bWanted && bCovered)
		{
			Patches[Index].Mesh->DestroyComponent();
			Patches.RemoveAtSwap(Index);
		}
	}
	// Look again soon while there is still ground to make.
	NextUpdate = Now + (Missing.Num() > Made ? 0.0 : 0.25);
}

void AKGLand::DropBlock(FKGBlock& Block)
{
	for (UInstancedStaticMeshComponent* Part : Block.Parts)
	{
		if (Part)
		{
			Part->DestroyComponent();
		}
	}
	Block.Parts.Empty();
}

void AKGLand::UpdateBuildings(const TArray<FVector>& Places, bool bNow)
{
	for (const bool bSmall : {false, true})
	{
		const TMap<FIntPoint, FLot>& Lots = bSmall ? SmallLots : BigLots;
		TMap<FIntPoint, FKGBlock>& Blocks = bSmall ? SmallBlocks : BigBlocks;
		const double Reach = bSmall ? SmallThingsWithin : BigThingsWithin;

		for (auto It = Blocks.CreateIterator(); It; ++It)
		{
			// A little further than where they appear, so they do not come and go at the edge.
			if (SquareDistance(It.Key(), LotSize, Places) > Reach + 60.0)
			{
				DropBlock(It.Value());
				It.RemoveCurrent();
			}
		}

		TArray<FIntPoint> Missing;
		for (const FIntPoint& Square : SquaresWithin(Places, LotSize, Reach))
		{
			const FLot* Lot = Lots.Find(Square);
			const FKGBlock* Block = Blocks.Find(Square);
			if (Lot && (!Block || Block->Loaded < Lot->Things.Num()))
			{
				Missing.Add(Square);
			}
		}
		Missing.Sort([&Places](const FIntPoint& A, const FIntPoint& B) { return SquareDistance(A, LotSize, Places) < SquareDistance(B, LotSize, Places); });

		// Two models a frame, the nearest square first.
		int32 Budget = bNow ? MAX_int32 : 2;
		for (const FIntPoint& Square : Missing)
		{
			FKGBlock& Block = Blocks.FindOrAdd(Square);
			int32 Index = 0;
			for (const TPair<int32, TArray<FTransform>>& Pair : Lots[Square].Things)
			{
				if (Index++ < Block.Loaded)
				{
					continue;
				}
				if (Budget-- <= 0)
				{
					break;
				}
				++Block.Loaded;
				if (UStaticMesh* Glass = KindGlass[Pair.Key])
				{
					Block.Parts.Add(AddInstances(Glass, Pair.Value, nullptr, false, Reach + LotSize));
				}
				Block.Parts.Add(AddInstances(KindMeshes[Pair.Key], Pair.Value, Kinds[Pair.Key].bImported ? nullptr : WallPaint.Get(), true, Reach + LotSize));
			}
			if (Budget <= 0)
			{
				break;
			}
		}
	}
}

void AKGLand::AddPlantInstances(FKGBlock& Block, int32 Plant, const TArray<FTransform>& Places, double SeenFrom)
{
	if (Places.IsEmpty())
	{
		return;
	}
	if (UStaticMesh* Mesh = PlantMeshes[Plant])
	{
		Block.Parts.Add(AddInstances(Mesh, Places, nullptr, false, SeenFrom));
		return;
	}

	// The simple cylinder and sphere are 100 cm wide with the centre in the middle.
	const UKGWorldSubsystem* Shapes = GetWorld()->GetSubsystem<UKGWorldSubsystem>();
	const FVector Size = Plants[Plant].Size;
	const EKGPlantShape Shape = Plants[Plant].Shape;
	auto Fit = [&Size](double From, double To, double Wide)
	{
		return FTransform(FQuat::Identity, FVector(0.0, 0.0, Size.Z * (From + To) * 50.0), FVector(Size.X * Wide, Size.Y * Wide, Size.Z * (To - From)));
	};
	const bool bTree = Shape != EKGPlantShape::Bush && Shape != EKGPlantShape::Tuft;
	const FTransform Leaves = !bTree ? Fit(0.0, 1.0, 1.0) : Shape == EKGPlantShape::Palm ? Fit(0.88, 1.0, 1.0) : Fit(0.4, 1.0, 1.0);
	TArray<FTransform> Tops;
	TArray<FTransform> Trunks;
	for (const FTransform& Place : Places)
	{
		Tops.Add(Leaves * Place);
		if (bTree)
		{
			Trunks.Add(FTransform(FQuat::Identity, FVector(0.0, 0.0, Size.Z * 45.0), FVector(0.35, 0.35, Size.Z * 0.9)) * Place);
		}
	}
	Block.Parts.Add(AddInstances(Shapes->Sphere, Tops, LeafPaint, false, SeenFrom));
	if (bTree)
	{
		Block.Parts.Add(AddInstances(Shapes->Cylinder, Trunks, TrunkPaint, false, SeenFrom));
	}
}

void AKGLand::AddPlants(FKGBlock& Block, const FIntPoint& Square, bool bAll)
{
	std::vector<KGWorld::FTree> Trees;
	const int32 Cells = FMath::RoundToInt32(LotSize / KGWorld::TreeCell);
	for (int32 Y = 0; Y < Cells; ++Y)
	{
		for (int32 X = 0; X < Cells; ++X)
		{
			KGWorld::ScatterTrees(Ground, Growth, Square.X * Cells + X, Square.Y * Cells + Y, false, Trees);
		}
	}
	TArray<TArray<FTransform>> Places;
	Places.SetNum(Plants.Num());
	for (const KGWorld::FTree& Tree : Trees)
	{
		// Bushes are too small to see from far away.
		const bool bLow = Plants[Tree.Tree].Shape == EKGPlantShape::Bush;
		if (bAll || (Tree.Rank < SomePlants && !bLow))
		{
			Places[Tree.Tree].Add(FTransform(FRotator(0.0, FMath::RadiansToDegrees(Tree.Turn), 0.0), ToWorld(Tree.Place), FVector(Tree.Scale)));
		}
	}
	Block.bAll = bAll;
	for (int32 Plant = 0; Plant < Plants.Num(); ++Plant)
	{
		AddPlantInstances(Block, Plant, Places[Plant], SomePlantsWithin + LotSize);
	}
}

void AKGLand::AddNearPlants(FKGBlock& Block, const FIntPoint& Cell)
{
	auto Place = [this](const KGWorld::FTree& Tree)
	{
		return FTransform(FRotator(0.0, FMath::RadiansToDegrees(Tree.Turn), 0.0), ToWorld(Tree.Place), FVector(Tree.Scale));
	};

	// What cars and people bump into: an unseen post in each tree. The same on every machine.
	std::vector<KGWorld::FTree> Trees;
	KGWorld::ScatterTrees(Ground, Growth, Cell.X, Cell.Y, false, Trees);
	TArray<FTransform> Posts;
	for (const KGWorld::FTree& Tree : Trees)
	{
		const FKGPlant& Plant = Plants[Tree.Tree];
		if (Plant.Shape != EKGPlantShape::Bush && Plant.Shape != EKGPlantShape::Tuft)
		{
			Posts.Add(FTransform(FQuat::Identity, FVector(0.0, 0.0, Plant.Size.Z * 35.0), FVector(0.4, 0.4, Plant.Size.Z * 0.7)) * Place(Tree));
		}
	}
	if (!Posts.IsEmpty())
	{
		UInstancedStaticMeshComponent* Part = AddInstances(GetWorld()->GetSubsystem<UKGWorldSubsystem>()->Cylinder, Posts, nullptr, true, NearPlantsWithin);
		Part->SetVisibility(false);
		Part->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
		Block.Parts.Add(Part);
	}

	if (GetNetMode() != NM_DedicatedServer)
	{
		std::vector<KGWorld::FTree> Low;
		KGWorld::ScatterTrees(Ground, Growth, Cell.X, Cell.Y, true, Low);
		TArray<TArray<FTransform>> Places;
		Places.SetNum(Plants.Num());
		for (const KGWorld::FTree& Tree : Low)
		{
			Places[Tree.Tree].Add(Place(Tree));
		}
		for (int32 Plant = 0; Plant < Plants.Num(); ++Plant)
		{
			AddPlantInstances(Block, Plant, Places[Plant], NearPlantsWithin * 1.5);
		}
	}
}

void AKGLand::UpdatePlants(const TArray<FVector>& Places, bool bNow)
{
	// Close by: solid trunks for everyone, and the small plants that are only drawn here.
	for (auto It = NearPlants.CreateIterator(); It; ++It)
	{
		if (SquareDistance(It.Key(), KGWorld::TreeCell, Places) > NearPlantsWithin + 20.0)
		{
			DropBlock(It.Value());
			It.RemoveCurrent();
		}
	}
	int32 Budget = bNow ? MAX_int32 : 1;
	for (const FIntPoint& Cell : SquaresWithin(Places, KGWorld::TreeCell, NearPlantsWithin))
	{
		if (Budget > 0 && !NearPlants.Contains(Cell))
		{
			AddNearPlants(NearPlants.Add(Cell), Cell);
			--Budget;
		}
	}
	if (GetNetMode() == NM_DedicatedServer)
	{
		return;
	}

	// On the host's machine only its own player's surroundings are drawn with plants.
	TArray<FVector> Eyes = { Places.Last() };
	if (const APlayerController* Player = GetWorld()->GetFirstPlayerController(); Player && Player->IsLocalController() && Player->GetPawn())
	{
		const KGWorld::FVec Point = ToMap(Player->GetPawn()->GetActorLocation());
		Eyes[0] = FVector(Point.X, Point.Y, Point.Z);
	}
	for (auto It = PlantBlocks.CreateIterator(); It; ++It)
	{
		if (SquareDistance(It.Key(), LotSize, Eyes) > SomePlantsWithin + 100.0)
		{
			DropBlock(It.Value());
			It.RemoveCurrent();
		}
	}
	FIntPoint Next(0, 0);
	double Nearest = MAX_dbl;
	for (const FIntPoint& Square : SquaresWithin(Eyes, LotSize, SomePlantsWithin))
	{
		const double Far = SquareDistance(Square, LotSize, Eyes);
		const FKGBlock* Block = PlantBlocks.Find(Square);
		// Keep every plant until well past the line, so a block is not remade again and again.
		const bool bRight = Block && (Block->bAll ? Far < AllPlantsWithin + 100.0 : Far >= AllPlantsWithin);
		if (!bRight && Far < Nearest)
		{
			Nearest = Far;
			Next = Square;
		}
	}
	// One block a frame, also at the start: the far ones may appear a moment later.
	if (Nearest < MAX_dbl)
	{
		FKGBlock& Block = PlantBlocks.FindOrAdd(Next);
		DropBlock(Block);
		AddPlants(Block, Next, Nearest < AllPlantsWithin);
	}
}

// ---------------------------------------------------------------- questions from the game

bool AKGLand::IsReady(const FVector& Place) const
{
	const KGWorld::FVec Point = ToMap(Place);
	const double Now = GetWorld()->GetTimeSeconds();
	return Patches.ContainsByPredicate([this, &Point, Now](const FKGGroundPatch& Have)
	{
		return Have.Patch.Level == 0 && Now >= Have.SolidAt && KGWorld::PatchDistance(Ground, Have.Patch, Point) <= 0.0;
	});
}

double AKGLand::WaterAbove(const FVector& Place) const
{
	const KGWorld::FVec Point = ToMap(Place);
	double Level = 0.0;
	const int32 X = FMath::RoundToInt32(Point.X / Ground.Cell);
	const int32 Y = FMath::RoundToInt32(Point.Y / Ground.Cell);
	return bBuilt && Ground.WaterPoint(X, Y, Level) ? (Level - Point.Z) * 100.0 : -MAX_dbl;
}
