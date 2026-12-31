#pragma once

#include "CoreMinimal.h"
#include "KGLayout.h"
#include "Subsystems/WorldSubsystem.h"
#include "KGWorldSubsystem.generated.h"

class UMaterialInterface;
class UPrimitiveComponent;
class UStaticMesh;

/**
 * Reads the layout file and builds the ground, roads, buildings and light from it.
 * Every machine builds its own copy, because nothing here moves. Cars are not built here:
 * the server spawns those in AKGGameMode.
 */
UCLASS(Config = Game)
class UKGWorldSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	UKGWorldSubsystem();

	const FKGLayout& GetLayout();

	/** What is wrong with the layout file, or empty. The HUD shows it. */
	const FString& GetProblem() const { return Problem; }

	/** Loads an imported model, or returns null if there is none yet. */
	static UStaticMesh* FindModel(const FString& Path);

	/** Paints one of the simple shapes below in a plain colour. */
	void Paint(UPrimitiveComponent* Shape, const FLinearColor& Color) const;

	UPROPERTY()
	TObjectPtr<UStaticMesh> Cube;

	UPROPERTY()
	TObjectPtr<UStaticMesh> Cylinder;

	UPROPERTY()
	TObjectPtr<UStaticMesh> Sphere;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;

private:
	void AddShape(AActor* Owner, UStaticMesh* Mesh, const FTransform& Transform, const FLinearColor* Color, bool bSolid) const;
	void AddLight(AActor* Owner) const;

	UPROPERTY(Config)
	FString LayoutFile;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> ShapeMaterial;

	FKGLayout Layout;
	FString Problem;
	bool bLoaded = false;
};
