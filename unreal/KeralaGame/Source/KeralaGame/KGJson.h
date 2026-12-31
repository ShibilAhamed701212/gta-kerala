// Reading JSON files that people edit by hand: every mistake is kept as one plain sentence.
#pragma once

#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Misc/FileHelper.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace KGJson
{
	using FJsonPtr = TSharedPtr<FJsonObject>;

	/** Reads the file and remembers the first problem, so the caller can check once at the end. */
	struct FReader
	{
		FString Problem;

		/** Returns the whole file, or null with Problem set. */
		FJsonPtr Open(const FString& Path)
		{
			FString Json;
			FJsonPtr Root;
			if (!FFileHelper::LoadFileToString(Json, *Path))
			{
				Fail(FString::Printf(TEXT("Could not read %s"), *Path));
				return nullptr;
			}
			const TSharedRef<TJsonReader<>> JsonReader = TJsonReaderFactory<>::Create(Json);
			if (!FJsonSerializer::Deserialize(JsonReader, Root) || !Root.IsValid())
			{
				Fail(FString::Printf(TEXT("%s is not valid JSON: %s"), *Path, *JsonReader->GetErrorMessage()));
				return nullptr;
			}
			return Root;
		}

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
	};
}
