// The street as data. Tools/check_layout.py checks the same rules outside Unreal.
#pragma once

#include "CoreMinimal.h"

struct FKGBox
{
	FVector Min = FVector::ZeroVector;
	FVector Max = FVector::ZeroVector;
};

/** A building model. Sizes are in Unreal's centimetres, in the space of the imported mesh. */
struct FKGBuildingModel
{
	FString Asset;
	FKGBox Box;
};

struct FKGWheelModel
{
	FString Asset;
	FVector Hub = FVector::ZeroVector;
	float Radius = 35.f;
	bool bSteers = false;
	bool bDriven = false;
};

struct FKGCarSpec
{
	/** Empty until there is a real model. The car is then drawn from simple shapes. */
	FString Asset;
	FKGBox Box;
	TArray<FKGWheelModel> Wheels;
	float Mass = 1180.f;
	float TopSpeedKmh = 115.f;
};

struct FKGPlacement
{
	FString Id;
	FName Model;
	FTransform Transform;
};

struct FKGRoad
{
	FString Id;
	TArray<FVector> Points;
	float Width = 700.f;
};

struct FKGLayout
{
	FString Name;

	/** The folder with the hills, water and roads, for the whole world. Empty for a single flat street. */
	FString World;

	/** The map point, in metres, that is the middle of the Unreal world. */
	FVector2D Origin = FVector2D::ZeroVector;
	FBox2D Ground = FBox2D(FVector2D(-20000.0, -20000.0), FVector2D(20000.0, 20000.0));
	TMap<FName, FKGBuildingModel> BuildingModels;
	TMap<FName, FKGCarSpec> CarModels;
	TArray<FKGPlacement> Buildings;
	TArray<FKGPlacement> Cars;
	TArray<FKGRoad> Roads;
	TArray<FTransform> Spawns;

	/** Returns an empty string when the file was read, otherwise what is wrong with it. */
	FString Load(const FString& Path);
};
