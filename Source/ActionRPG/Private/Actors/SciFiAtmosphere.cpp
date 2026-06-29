// Copyright Epic Games, Inc. All Rights Reserved.

#include "Actors/SciFiAtmosphere.h"
#include "Components/PostProcessComponent.h"

ASciFiAtmosphere::ASciFiAtmosphere()
{
	PrimaryActorTick.bCanEverTick = false;

	PostProcess = CreateDefaultSubobject<UPostProcessComponent>(TEXT("PostProcess"));
	RootComponent = PostProcess;

	// Affect the entire level and win over any existing post-process volume
	PostProcess->bUnbound = true;
	PostProcess->Priority = 100.0f;

	FPostProcessSettings& S = PostProcess->Settings;

	// Cool, bluish color grade — the core of the sci-fi mood
	S.bOverride_SceneColorTint = true;
	S.SceneColorTint = FLinearColor(0.80f, 0.92f, 1.15f, 1.0f);

	S.bOverride_ColorSaturation = true;
	S.ColorSaturation = FVector4(0.95f, 1.02f, 1.18f, 1.0f);

	S.bOverride_ColorContrast = true;
	S.ColorContrast = FVector4(1.05f, 1.05f, 1.12f, 1.0f);

	S.bOverride_ColorGamma = true;
	S.ColorGamma = FVector4(1.0f, 1.0f, 1.0f, 0.96f); // slightly deepen shadows

	// Glow on bright/emissive surfaces — reads as "energy / hologram"
	S.bOverride_BloomIntensity = true;
	S.BloomIntensity = 1.4f;

	// Subtle lens character for a hi-tech screen feel
	S.bOverride_VignetteIntensity = true;
	S.VignetteIntensity = 0.45f;

	S.bOverride_SceneFringeIntensity = true;
	S.SceneFringeIntensity = 1.2f; // mild chromatic aberration

	S.bOverride_FilmGrainIntensity = true;
	S.FilmGrainIntensity = 0.08f;
}
