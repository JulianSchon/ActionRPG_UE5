// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "ActionRPG.h"
#include "GameFramework/Actor.h"
#include "SciFiAtmosphere.generated.h"

class UPostProcessComponent;

/**
 * Drop one of these into a level to retheme the whole scene with a cool, high-tech sci-fi color grade.
 * Uses an unbound post-process volume (affects the entire level regardless of camera position), so it needs
 * no Material Editor work. Tweak the look on the PostProcess component's Settings in the Details panel.
 */
UCLASS(Blueprintable)
class ACTIONRPG_API ASciFiAtmosphere : public AActor
{
	GENERATED_BODY()

public:
	ASciFiAtmosphere();

	/** Scene-wide post-process settings that produce the sci-fi look */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = SciFi)
	UPostProcessComponent* PostProcess;
};
