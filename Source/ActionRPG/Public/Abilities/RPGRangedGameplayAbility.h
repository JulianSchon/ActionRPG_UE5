// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "Abilities/RPGGameplayAbility.h"
#include "RPGRangedGameplayAbility.generated.h"

class ARPGProjectile;
class URPGRangedWeaponItem;

/**
 * Gameplay ability for firing projectiles. Blueprint a child of this for a specific weapon's fire logic
 * (play a montage, then call FireProjectile from an anim notify or montage event).
 */
UCLASS()
class ACTIONRPG_API URPGRangedGameplayAbility : public URPGGameplayAbility
{
	GENERATED_BODY()

public:
	/** Returns the ranged weapon item that granted this ability, or null if it wasn't granted by one */
	UFUNCTION(BlueprintCallable, BlueprintPure, Category = Ability)
	URPGRangedWeaponItem* GetSourceRangedWeapon() const;

	/**
	 * Spawns a projectile from MuzzleLocation aimed at TargetLocation, pre-loaded with the gameplay effects
	 * named by EffectContainerTag (built the same way melee damage is). If ProjectileClassOverride is null,
	 * the source weapon's ProjectileClass is used. Returns the spawned projectile (for attaching FX) or null.
	 */
	UFUNCTION(BlueprintCallable, Category = Ability, meta = (AutoCreateRefTerm = "EventData"))
	ARPGProjectile* FireProjectile(FGameplayTag EffectContainerTag, FVector MuzzleLocation, FVector TargetLocation, const FGameplayEventData& EventData, TSubclassOf<ARPGProjectile> ProjectileClassOverride);

	/**
	 * Convenience helper: fires a projectile straight along the avatar's forward direction. Computes a muzzle
	 * point in front of and slightly above the avatar, and aims at a point Range units ahead. Returns the projectile.
	 */
	UFUNCTION(BlueprintCallable, Category = Ability, meta = (AutoCreateRefTerm = "EventData"))
	ARPGProjectile* FireProjectileForward(FGameplayTag EffectContainerTag, const FGameplayEventData& EventData, TSubclassOf<ARPGProjectile> ProjectileClassOverride, float MuzzleForwardOffset = 120.0f, float MuzzleHeight = 60.0f, float Range = 10000.0f);
};
