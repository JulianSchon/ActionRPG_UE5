// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "Items/RPGWeaponItem.h"
#include "RPGRangedWeaponItem.generated.h"

class ARPGProjectile;

/** Native base class for ranged weapons (energy guns, blasters). Blueprint this to define a specific weapon. */
UCLASS()
class ACTIONRPG_API URPGRangedWeaponItem : public URPGWeaponItem
{
	GENERATED_BODY()

public:
	URPGRangedWeaponItem()
		: ProjectileSpeed(3000.0f)
		, FireRate(4.0f)
	{}

	/** Projectile actor spawned each time this weapon fires */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = Ranged)
	TSubclassOf<ARPGProjectile> ProjectileClass;

	/** Muzzle speed of fired projectiles, in cm/s */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = Ranged)
	float ProjectileSpeed;

	/** Shots per second this weapon can fire */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = Ranged)
	float FireRate;
};
