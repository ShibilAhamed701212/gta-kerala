#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "KGWalkAnimation.generated.h"

class UAnimSequence;

/** Mixes standing, walking and running by how fast the person goes. Done in code, so it needs no file made in the editor. */
UCLASS(Transient, NotBlueprintable)
class UKGWalkAnimation : public UAnimInstance
{
	GENERATED_BODY()

public:
	/** Idle, Walk and Run. */
	static constexpr int32 MoveCount = 3;

	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

	UPROPERTY(Transient)
	TObjectPtr<UAnimSequence> Moves[MoveCount];

	float Times[MoveCount] = {};
	float Weights[MoveCount] = {1.f, 0.f, 0.f};

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
};
