#include "KGLayout.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	using FJsonPtr = TSharedPtr<FJsonObject>;

	/** Reads the file and remembers the first problem, so the caller can check once at the end. */
	struct FReader
	{
		FString Problem;

		void Fail(const FString& Text)
		{
			if (Problem.IsEmpty())
			{
				Problem = Text;
			}
		}

		TArray<double> Numbers(const FJsonPtr& From, const TCHAR* Field, int32 Count)
		{
			TArray<double> Out;
			const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
			if (From->TryGetArrayField(Field, Values))
			{
				for (const TSharedPtr<FJsonValue>& Value : *Values)
				{
					double Number = 0.0;
					if (Value.IsValid() && Value->TryGetNumber(Number))
					{
						Out.Add(Number);
					}
				}
			}
			if (Out.Num() != Count)
			{
				Fail(FString::Printf(TEXT("\"%s\" needs %d numbers"), Field, Count));
				Out.SetNumZeroed(Count);
			}
			return Out;
		}

		double Number(const FJsonPtr& From, const TCHAR* Field)
		{
			double Out = 0.0;
			if (!From->TryGetNumberField(Field, Out))
			{
				Fail(FString::Printf(TEXT("\"%s\" needs a number"), Field));
			}
			return Out;
		}

		FString Text(const FJsonPtr& From, const TCHAR* Field)
		{
			FString Out;
			if (!From->TryGetStringField(Field, Out))
			{
				Fail(FString::Printf(TEXT("\"%s\" needs a text"), Field));
			}
			return Out;
		}

		TArray<FJsonPtr> Objects(const FJsonPtr& From, const TCHAR* Field)
		{
			TArray<FJsonPtr> Out;
			const TArray<TSharedPtr<FJsonValue>>* Values = nullptr;
			if (!From->TryGetArrayField(Field, Values))
			{
				Fail(FString::Printf(TEXT("\"%s\" needs a list"), Field));
				return Out;
			}
			for (const TSharedPtr<FJsonValue>& Value : *Values)
			{
				const TSharedPtr<FJsonObject>* Object = nullptr;
				if (Value.IsValid() && Value->TryGetObject(Object))
				{
					Out.Add(*Object);
				}
				else
				{
					Fail(FString::Printf(TEXT("\"%s\" has an entry that is not in { }"), Field));
				}
			}
			return Out;
		}

		/** A point inside a model file: metres, x right, y up, z towards the front. The importer turns it into x, z, y. */
		FVector ModelPoint(const FJsonPtr& From, const TCHAR* Field)
		{
			const TArray<double> V = Numbers(From, Field, 3);
			return FVector(V[0], V[2], V[1]) * 100.0;
		}

		/** The map point that becomes the middle of the Unreal world. */
		FVector2D Origin = FVector2D::ZeroVector;

		/** A point on the map: metres east, south, up, the same as in the world design files and in Unreal's top view. */
		FVector MapPoint(const FJsonPtr& From, const TCHAR* Field)
		{
			const TArray<double> V = Numbers(From, Field, 3);
			return FVector(V[0] - Origin.X, V[1] - Origin.Y, V[2]) * 100.0;
		}

		FVector2D MapCorner(const FJsonPtr& From, const TCHAR* Field)
		{
			const TArray<double> V = Numbers(From, Field, 2);
			return (FVector2D(V[0], V[1]) - Origin) * 100.0;
		}

		/** "faces" is a compass direction: 0 north, 90 east. Unreal's yaw is 0 along +X, which is east here. */
		double Yaw(const FJsonPtr& From)
		{
			return Number(From, TEXT("faces")) - 90.0;
		}

		FKGPlacement Placement(const FJsonPtr& From, double YawOffset)
		{
			FKGPlacement Out;
			Out.Id = Text(From, TEXT("id"));
			Out.Model = FName(*Text(From, TEXT("model")));
			Out.Transform = FTransform(FRotator(0.0, Yaw(From) + YawOffset, 0.0), MapPoint(From, TEXT("at")));
			return Out;
		}
	};
}

FString FKGLayout::Load(const FString& Path)
{
	FString Json;
	if (!FFileHelper::LoadFileToString(Json, *Path))
	{
		return FString::Printf(TEXT("Could not read %s"), *Path);
	}
	FJsonPtr Root;
	const TSharedRef<TJsonReader<>> JsonReader = TJsonReaderFactory<>::Create(Json);
	if (!FJsonSerializer::Deserialize(JsonReader, Root) || !Root.IsValid())
	{
		return FString::Printf(TEXT("%s is not valid JSON: %s"), *Path, *JsonReader->GetErrorMessage());
	}

	FReader Read;
	if (Read.Number(Root, TEXT("version")) != 1.0)
	{
		Read.Fail(TEXT("\"version\" must be 1"));
	}
	Name = Read.Text(Root, TEXT("name"));

	const TArray<double> Middle = Read.Numbers(Root, TEXT("origin"), 2);
	Read.Origin = FVector2D(Middle[0], Middle[1]);
	Ground = FBox2D(Read.MapCorner(Root, TEXT("ground_from")), Read.MapCorner(Root, TEXT("ground_to")));

	for (const FJsonPtr& Item : Read.Objects(Root, TEXT("building_models")))
	{
		FKGBuildingModel Model;
		Model.Asset = Read.Text(Item, TEXT("asset"));
		Model.Box.Min = Read.ModelPoint(Item, TEXT("min"));
		Model.Box.Max = Read.ModelPoint(Item, TEXT("max"));
		BuildingModels.Add(FName(*Read.Text(Item, TEXT("id"))), Model);
	}
	for (const FJsonPtr& Item : Read.Objects(Root, TEXT("car_models")))
	{
		FKGCarSpec Model;
		Model.Asset = Read.Text(Item, TEXT("asset"));
		Model.Box.Min = Read.ModelPoint(Item, TEXT("min"));
		Model.Box.Max = Read.ModelPoint(Item, TEXT("max"));
		Model.Mass = Read.Number(Item, TEXT("mass_kg"));
		Model.TopSpeedKmh = Read.Number(Item, TEXT("top_speed_kmh"));
		for (const FJsonPtr& WheelItem : Read.Objects(Item, TEXT("wheels")))
		{
			FKGWheelModel Wheel;
			Wheel.Asset = Read.Text(WheelItem, TEXT("asset"));
			Wheel.Hub = Read.ModelPoint(WheelItem, TEXT("hub"));
			Wheel.Radius = Read.Number(WheelItem, TEXT("radius")) * 100.0;
			WheelItem->TryGetBoolField(TEXT("steers"), Wheel.bSteers);
			WheelItem->TryGetBoolField(TEXT("driven"), Wheel.bDriven);
			Model.Wheels.Add(Wheel);
		}
		if (Model.Wheels.Num() < 3 || Model.Mass <= 0.f || Model.TopSpeedKmh <= 0.f)
		{
			Read.Fail(TEXT("a car model needs at least 3 wheels, a mass and a top speed"));
		}
		CarModels.Add(FName(*Read.Text(Item, TEXT("id"))), Model);
	}

	for (const FJsonPtr& Item : Read.Objects(Root, TEXT("buildings")))
	{
		// The front of an imported model points along Unreal's +Y instead of +X, so turn it back by 90.
		Buildings.Add(Read.Placement(Item, -90.0));
		if (!BuildingModels.Contains(Buildings.Last().Model))
		{
			Read.Fail(FString::Printf(TEXT("building %s uses an unknown model"), *Buildings.Last().Id));
		}
	}
	for (const FJsonPtr& Item : Read.Objects(Root, TEXT("cars")))
	{
		// A car's own code already points its model forwards.
		Cars.Add(Read.Placement(Item, 0.0));
		if (!CarModels.Contains(Cars.Last().Model))
		{
			Read.Fail(FString::Printf(TEXT("car %s uses an unknown model"), *Cars.Last().Id));
		}
	}
	for (const FJsonPtr& Item : Read.Objects(Root, TEXT("player_spawns")))
	{
		Spawns.Add(FTransform(FRotator(0.0, Read.Yaw(Item), 0.0), Read.MapPoint(Item, TEXT("at"))));
	}
	if (Spawns.IsEmpty())
	{
		Read.Fail(TEXT("\"player_spawns\" needs at least one place"));
	}
	for (const FJsonPtr& Item : Read.Objects(Root, TEXT("roads")))
	{
		FKGRoad Road;
		Road.Id = Read.Text(Item, TEXT("id"));
		Road.Width = Read.Number(Item, TEXT("width")) * 100.0;
		for (const FJsonPtr& Point : Read.Objects(Item, TEXT("points")))
		{
			Road.Points.Add(Read.MapPoint(Point, TEXT("at")));
		}
		Roads.Add(Road);
	}
	return Read.Problem;
}
