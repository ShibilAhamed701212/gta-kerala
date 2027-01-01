#include "KGWalkAnimation.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "GameFramework/Pawn.h"

namespace
{
	/** How fast the feet go over the ground in the walking and running movements, in cm a second. See Tools/prepare_people.py. */
	constexpr float WalkPace = 167.f;
	constexpr float RunPace = 579.f;

	/** Works out the pose, away from the game thread, from a copy of the numbers. */
	struct FKGWalkProxy : public FAnimInstanceProxy
	{
		using FAnimInstanceProxy::FAnimInstanceProxy;

		virtual void PreUpdate(UAnimInstance* Instance, float DeltaSeconds) override
		{
			FAnimInstanceProxy::PreUpdate(Instance, DeltaSeconds);
			const UKGWalkAnimation* Walk = CastChecked<UKGWalkAnimation>(Instance);
			for (int32 Index = 0; Index < UKGWalkAnimation::MoveCount; ++Index)
			{
				Moves[Index] = Walk->Moves[Index];
				Times[Index] = Walk->Times[Index];
				Weights[Index] = Walk->Weights[Index];
			}
		}

		virtual bool Evaluate(FPoseContext& Output) override
		{
			TArray<FCompactPose, TInlineAllocator<UKGWalkAnimation::MoveCount>> Poses;
			TArray<FBlendedCurve, TInlineAllocator<UKGWalkAnimation::MoveCount>> Curves;
			TArray<UE::Anim::FStackAttributeContainer, TInlineAllocator<UKGWalkAnimation::MoveCount>> Attributes;
			TArray<float, TInlineAllocator<UKGWalkAnimation::MoveCount>> Shares;
			float Total = 0.f;
			for (int32 Index = 0; Index < UKGWalkAnimation::MoveCount; ++Index)
			{
				if (!Moves[Index] || Weights[Index] < 0.01f)
				{
					continue;
				}
				FCompactPose& Pose = Poses.AddDefaulted_GetRef();
				Pose.SetBoneContainer(&Output.Pose.GetBoneContainer());
				FBlendedCurve& Curve = Curves.AddDefaulted_GetRef();
				Curve.InitFrom(Output.Curve);
				FAnimationPoseData Data(Pose, Curve, Attributes.AddDefaulted_GetRef());
				Moves[Index]->GetAnimationPose(Data, FAnimExtractContext(static_cast<double>(Times[Index]), false));
				Shares.Add(Weights[Index]);
				Total += Weights[Index];
			}
			if (Poses.IsEmpty())
			{
				Output.ResetToRefPose();
				return true;
			}
			for (float& Share : Shares)
			{
				Share /= Total;
			}
			FAnimationPoseData Data(Output);
			FAnimationRuntime::BlendPosesTogether(Poses, Curves, Attributes, Shares, Data);
			return true;
		}

		const UAnimSequence* Moves[UKGWalkAnimation::MoveCount] = {};
		float Times[UKGWalkAnimation::MoveCount] = {};
		float Weights[UKGWalkAnimation::MoveCount] = {};
	};
}

FAnimInstanceProxy* UKGWalkAnimation::CreateAnimInstanceProxy()
{
	return new FKGWalkProxy(this);
}

void UKGWalkAnimation::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);
	const APawn* Person = TryGetPawnOwner();
	const float Speed = Person ? Person->GetVelocity().Size2D() : 0.f;
	const int32 Wanted = Speed < 15.f ? 0 : Speed < 380.f ? 1 : 2;
	const float Rates[MoveCount] = {1.f, Speed / WalkPace, Speed / RunPace};
	for (int32 Index = 0; Index < MoveCount; ++Index)
	{
		// A change takes about a fifth of a second.
		Weights[Index] = FMath::FInterpConstantTo(Weights[Index], Index == Wanted ? 1.f : 0.f, DeltaSeconds, 5.f);
		if (Moves[Index])
		{
			Times[Index] = FMath::Fmod(Times[Index] + DeltaSeconds * Rates[Index], Moves[Index]->GetPlayLength());
		}
	}
}
