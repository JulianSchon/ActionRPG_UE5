// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "ActionRPG.h"
#include "GameFramework/Actor.h"
#include "GameplayEffectTypes.h"
#include "RPGProjectile.generated.h"

class USphereComponent;
class UProjectileMovementComponent;
class UStaticMeshComponent;

/**
 * Base class for ranged projectiles (energy bolts, plasma, etc).
 * The firing ability pre-builds gameplay effect specs and hands them to the projectile;
 * on impact the projectile applies those specs to whatever it hits, reusing the same
 * damage path as melee attacks. Designed to be blueprinted to add visuals (mesh/FX/sound).
 */
UCLASS(Abstract, Blueprintable)
class ACTIONRPG_API ARPGProjectile : public AActor
{
	GENERATED_BODY()

public:
	ARPGProjectile();

	/** Spherical collision used for hit detection; also the root component */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Projectile)
	USphereComponent* CollisionComponent;

	/** Drives the projectile's flight */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Projectile)
	UProjectileMovementComponent* ProjectileMovement;

	/** Visual body, defaulted to a small sphere in C++ so the bolt is visible with no editor setup */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = Projectile)
	UStaticMeshComponent* MeshComponent;

	/** Gameplay effects applied to the actor this projectile hits. Set by the firing ability at spawn time. */
	UPROPERTY(BlueprintReadWrite, Category = Projectile)
	TArray<FGameplayEffectSpecHandle> GameplayEffectSpecsToApply;

	/** The actor that fired this projectile; ignored on hit so the shooter is never damaged by their own shot */
	UPROPERTY(BlueprintReadWrite, Category = Projectile)
	AActor* InstigatorActor;

	/** Launches the projectile along ShootDirection using the movement component's configured speed */
	UFUNCTION(BlueprintCallable, Category = Projectile)
	void LaunchInDirection(const FVector& ShootDirection);

protected:
	/** Bound to the collision component's hit event */
	UFUNCTION()
	void OnHit(UPrimitiveComponent* HitComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, FVector NormalImpulse, const FHitResult& Hit);

	/** Applies all carried effect specs to the target's ability system, if it has one. Returns true if any were applied. */
	bool ApplyEffectsToTarget(AActor* TargetActor);

	/** Blueprint hook for impact FX/sound, called just before the projectile is destroyed */
	UFUNCTION(BlueprintImplementableEvent, Category = Projectile)
	void OnProjectileImpact(const FHitResult& Hit, bool bHitValidTarget);
};
