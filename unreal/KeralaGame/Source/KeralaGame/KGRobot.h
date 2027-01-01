// A player that follows a list of steps, for testing without hands on the keys. Left out of the finished game.
#pragma once

#include "CoreMinimal.h"
#include "KGRobot.generated.h"

class AKGPlayerController;

/**
 * Started with -KGRobot=<file>. Each line of the file is: seconds to wait, then one action.
 *   keys <forward> <right>     hold the movement keys, from -1 to 1
 *   run <0 or 1>, space <0 or 1>, use, reset
 *   look <yaw> <pitch>         turn the view
 *   go <x> <y> <z>             jump to a place, in metres on the map, never below the ground
 *   find_car                   walk to the nearest free car
 *   picture <name>             save a picture in Saved/Screenshots/Robot
 *   quit
 * It presses the same keys a person would, so it also tests the rules for getting in and out.
 */
UCLASS()
class UKGRobot : public UObject
{
	GENERATED_BODY()

public:
	/** Null when the game was not started with -KGRobot. */
	static UKGRobot* Make(AKGPlayerController* Player);

	void Tick(AKGPlayerController& Player, float DeltaTime);

private:
	void Do(AKGPlayerController& Player, const FString& Line);

	TArray<FString> Lines;
	int32 Next = 0;
	float Wait = 0.f;
	float SinceReport = 0.f;
	int32 Frames = 0;
	float Slowest = 0.f;
	bool bFindCar = false;
};
