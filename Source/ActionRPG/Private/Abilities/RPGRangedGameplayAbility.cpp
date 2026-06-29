// Copyright Epic Games, Inc. All Rights Reserved.

#include "Abilities/RPGRangedGameplayAbility.h"
#include "Actors/RPGProjectile.h"
#include "Items/RPGRangedWeaponItem.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

URPGRangedWeaponItem* URPGRangedGameplayAbility::GetSourceRangedWeapon() const
{
	return Cast<URPGRangedWeaponItem>(GetCurrentSourceObject());
}

ARPGProjectile* URPGRangedGameplayAbility::FireProjectile(FGameplayTag EffectContainerTag, FVector MuzzleLocation, FVector TargetLocation, const FGameplayEventData& EventData, TSubclassOf<ARPGProjectile> ProjectileClassOverride)
{
	// Resolve which projectile to spawn: explicit override first, then the source weapon's default
	TSubclassOf<ARPGProjectile> ProjectileClass = ProjectileClassOverride;
	if (!ProjectileClass)
	{
		if (URPGRangedWeaponItem* Weapon = GetSourceRangedWeapon())
		{
			ProjectileClass = Weapon->ProjectileClass;
		}
	}
	if (!ProjectileClass)
	{
		return nullptr;
	}

	AActor* AvatarActor = GetAvatarActorFromActorInfo();
	UWorld* World = AvatarActor ? AvatarActor->GetWorld() : nullptr;
	if (!World)
	{
		return nullptr;
	}

	// Build the damage effect specs from the container (target type, if any, is ignored — the projectile finds its own target)
	const FRPGGameplayEffectContainerSpec ContainerSpec = MakeEffectContainerSpec(EffectContainerTag, EventData);

	const FVector Direction = (TargetLocation - MuzzleLocation).GetSafeNormal();
	const FTransform SpawnTransform(Direction.Rotation(), MuzzleLocation);

	ARPGProjectile* Projectile = World->SpawnActorDeferred<ARPGProjectile>(
		ProjectileClass, SpawnTransform, AvatarActor, Cast<APawn>(AvatarActor),
		ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
	if (!Projectile)
	{
		return nullptr;
	}

	Projectile->InstigatorActor = AvatarActor;
	Projectile->GameplayEffectSpecsToApply = ContainerSpec.TargetGameplayEffectSpecs;
	if (Projectile->CollisionComponent)
	{
		// Never let the bolt collide with the shooter on its way out
		Projectile->CollisionComponent->IgnoreActorWhenMoving(AvatarActor, true);
	}

	UGameplayStatics::FinishSpawningActor(Projectile, SpawnTransform);
	Projectile->LaunchInDirection(Direction);

	return Projectile;
}

ARPGProjectile* URPGRangedGameplayAbility::FireProjectileForward(FGameplayTag EffectContainerTag, const FGameplayEventData& EventData, TSubclassOf<ARPGProjectile> ProjectileClassOverride, float MuzzleForwardOffset, float MuzzleHeight, float Range)
{
	AActor* AvatarActor = GetAvatarActorFromActorInfo();
	if (!AvatarActor)
	{
		return nullptr;
	}

	const FVector ActorLocation = AvatarActor->GetActorLocation();
	const FVector Forward = AvatarActor->GetActorForwardVector();
	const FVector MuzzleLocation = ActorLocation + Forward * MuzzleForwardOffset + FVector(0.0f, 0.0f, MuzzleHeight);
	const FVector TargetLocation = MuzzleLocation + Forward * Range;

	return FireProjectile(EffectContainerTag, MuzzleLocation, TargetLocation, EventData, ProjectileClassOverride);
}
