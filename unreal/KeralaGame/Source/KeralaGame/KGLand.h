// The whole world: hills, water, roads, bridges, the tunnel, plants and buildings, loaded round the players.
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "KGWorldModel.h"
#include "KGLand.generated.h"

class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UProceduralMeshComponent;
class UStaticMesh;
class UTexture2D;
struct FKGLayout;

/** The simple shape that stands in for a plant until its model is imported. */
enum class EKGPlantShape : uint8 { Tuft, Bush, Palm, Round, Tall };

struct FKGPlant
{
	FString Asset;
	/** Across, along and up, in metres. */
	FVector Size = FVector::OneVector;
	EKGPlantShape Shape = EKGPlantShape::Bush;
};

/** Things that are loaded and dropped together, one square of the map. */
USTRUCT()
struct FKGBlock
{
	GENERATED_BODY()

	UPROPERTY()
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> Parts;

	/** Plants only: whether every plant is here, or only the few that are drawn far away. */
	bool bAll = false;

	/** Buildings only: how many of the square's models are here. A model can have more than one part. */
	int32 Loaded = 0;
};

/** One square of ground. */
USTRUCT()
struct FKGGroundPatch
{
	GENERATED_BODY()

	UPROPERTY()
	TObjectPtr<UProceduralMeshComponent> Mesh;

	KGWorld::FPatch Patch;

	/** When it becomes safe to stand on. Its solid shape is made in the background. */
	double SolidAt = 0.0;
};

/**
 * Every machine makes its own copy of the world from the same files, so nothing here is sent over the
 * network. The server keeps solid ground and buildings near every player, a player's machine only near its own.
 */
UCLASS()
class AKGLand : public AActor
{
	GENERATED_BODY()

public:
	AKGLand();

	/** Reads the world files and builds the roads and the first ground. Returns what went wrong, or nothing. */
	FString Build(const FKGLayout& Layout, const FString& Folder);

	virtual void Tick(float DeltaTime) override;

	/** Makes the ground and buildings round a place at once, before someone is put there. */
	void Prepare(const FVector& Place);

	/** From metres on the map to Unreal's centimetres. */
	FVector ToWorld(const KGWorld::FVec& Point) const;

	/** The height of the ground at a place on the map, all in metres. */
	double GroundHeight(double X, double Y) const { return Ground.HeightAt(X, Y); }

	/** Is there solid ground to stand on at this place yet? */
	bool IsReady(const FVector& Place) const;

	/** How far the water surface is above a point, in cm. Negative above the water and on dry land. */
	double WaterAbove(const FVector& Place) const;

private:
	FString LoadPictures(const FString& Folder);
	FString LoadRoads(const FString& Folder);
	FString LoadPlants(const FString& Folder);

	void MakeCover();
	void BuildRoads();
	void HangWires(const FKGLayout& Layout);
	void AddWalls();
	void SortBuildings(const FKGLayout& Layout);

	/** Brings the world up to date for these places. bNow does it all at once, otherwise a little each frame. */
	void Update(const TArray<FVector>& Places, bool bNow);
	void UpdateGround(const TArray<FVector>& Places, bool bNow);
	void UpdateBuildings(const TArray<FVector>& Places, bool bNow);
	void UpdatePlants(const TArray<FVector>& Places, bool bNow);

	/** Where the players are, on the map in metres. */
	TArray<FVector> FindViewers() const;

	void AddPatch(const KGWorld::FPatch& Patch, bool bNow);
	void AddPlants(FKGBlock& Block, const FIntPoint& Square, bool bAll);
	void AddNearPlants(FKGBlock& Block, const FIntPoint& Cell);
	void DropBlock(FKGBlock& Block);

	UProceduralMeshComponent* AddMesh(const std::vector<KGWorld::FSurface>& Surfaces, const FVector& Place, bool bSolid, bool bInBackground);
	UInstancedStaticMeshComponent* AddInstances(UStaticMesh* Mesh, const TArray<FTransform>& Places, UMaterialInterface* Paint, bool bSolid, double SeenFrom);
	void AddPlantInstances(FKGBlock& Block, int32 Plant, const TArray<FTransform>& Places, double SeenFrom);

	/** Between the map in metres and Unreal's centimetres. */
	KGWorld::FVec ToMap(const FVector& Place) const;

	TArray64<uint8> HeightData;
	TArray64<uint8> WaterData;
	TArray64<uint8> KindData;
	KGWorld::FGround Ground;
	std::vector<KGWorld::FRoad> Roads;
	std::vector<KGWorld::FGrowth> Growth;
	TArray<FString> KindNames;
	TArray<FKGPlant> Plants;
	FVector2D Origin = FVector2D::ZeroVector;
	FVector FirstPlace = FVector::ZeroVector;
	double NextUpdate = 0.0;
	bool bBuilt = false;

	/** The buildings of one square, by model. Small things such as walls and poles are only loaded close by. */
	struct FLot
	{
		TMap<int32, TArray<FTransform>> Things;
	};
	TMap<FIntPoint, FLot> BigLots;
	TMap<FIntPoint, FLot> SmallLots;

	/** One for each building model: the mesh, or a cube and the box to stretch it to. */
	struct FKind
	{
		FTransform Fit;
		bool bImported = false;
		bool bSmall = false;
	};
	TArray<FKind> Kinds;

	UPROPERTY()
	TArray<TObjectPtr<UStaticMesh>> KindMeshes;

	/** The windows of a building model, which are a mesh of their own. Null where there are none. */
	UPROPERTY()
	TArray<TObjectPtr<UStaticMesh>> KindGlass;

	UPROPERTY()
	TArray<TObjectPtr<UStaticMesh>> PlantMeshes;

	/** One plain colour for each kind of ground, then for the stand-ins. */
	UPROPERTY()
	TArray<TObjectPtr<UMaterialInterface>> Paints;

	/** What grows where, for the ground's material. */
	UPROPERTY()
	TObjectPtr<UTexture2D> Cover;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> WallPaint;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> TrunkPaint;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> LeafPaint;

	UPROPERTY()
	TArray<FKGGroundPatch> Patches;

	UPROPERTY()
	TMap<FIntPoint, FKGBlock> BigBlocks;

	UPROPERTY()
	TMap<FIntPoint, FKGBlock> SmallBlocks;

	UPROPERTY()
	TMap<FIntPoint, FKGBlock> PlantBlocks;

	UPROPERTY()
	TMap<FIntPoint, FKGBlock> NearPlants;
};
