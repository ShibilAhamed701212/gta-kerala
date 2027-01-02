#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "KGLiveView.generated.h"

class AKGPlayerController;
class FKGFrameSender;
class FKGFrameTaker;
class FSocket;

/**
 * Lets one person play from a web page. Hands the finished pictures to a program on the same machine, and presses the
 * keys that come back. unreal/colab/live.py is that program. Turned on with -KGLive=PORT: pictures go to PORT, and keys
 * come from PORT + 1. Only connects to this machine itself.
 */
UCLASS()
class UKGLiveView : public UObject
{
	GENERATED_BODY()

public:
	/** Null unless the game was started with -KGLive. */
	static UKGLiveView* Make(AKGPlayerController* Player);

	void Tick(AKGPlayerController& Player, float DeltaTime);
	virtual void BeginDestroy() override;

private:
	void Start();
	void ReadKeys(AKGPlayerController& Player);
	void Do(AKGPlayerController& Player, const FString& Line);

	int32 Port = 0;
	float PicturesPerSecond = 30.f; // -KGLivePictures=
	TSharedPtr<FKGFrameSender> Sender;
	TSharedPtr<FKGFrameTaker> Taker;
	FSocket* KeySocket = nullptr;
	TArray<uint8> Unread;
	float SinceTry = 10.f;
};
