#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "KGHUD.generated.h"

/** The key list, the speed, and what the E key would do. */
UCLASS()
class AKGHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;
};
