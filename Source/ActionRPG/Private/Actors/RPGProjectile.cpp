// Copyright Epic Games, Inc. All Rights Reserved.

#include "Actors/RPGProjectile.h"
#include "Components/SphereComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/ProjectileMovementComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"
#include "AbilitySystemComponent.h"
#include "AbilitySystemBlueprintLibrary.h"

ARPGProjectile::ARPGProjectile()
{
	PrimaryActorTick.bCanEverTick = false;

	// Collision sphere drives hit detection and is the root
	CollisionComponent = CreateDefaultSubobject<USphereComponent>(TEXT("CollisionComponent"));
	CollisionComponent->InitSphereRadius(16.0f);
	CollisionComponent->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	CollisionComponent->SetCollisionObjectType(ECC_WorldDynamic);
	CollisionComponent->SetCollisionResponseToAllChannels(ECR_Ignore);
	CollisionComponent->SetCollisionResponseToChannel(ECC_WorldStatic, ECR_Block);
	CollisionComponent->SetCollisionResponseToChannel(ECC_WorldDynamic, ECR_Block);
	CollisionComponent->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	CollisionComponent->CanCharacterStepUpOn = ECB_No;
	CollisionComponent->OnComponentHit.AddDynamic(this, &ARPGProjectile::OnHit);
	RootComponent = CollisionComponent;

	// Visible body: a small sphere with a basic material, all set up in C++ so the editor needs no mesh/material work
	MeshComponent = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MeshComponent"));
	MeshComponent->SetupAttachment(CollisionComponent);
	MeshComponent->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	MeshComponent->SetRelativeScale3D(FVector(0.3f));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMeshFinder(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	if (SphereMeshFinder.Succeeded())
	{
		MeshComponent->SetStaticMesh(SphereMeshFinder.Object);
	}
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> BoltMaterialFinder(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	if (BoltMaterialFinder.Succeeded())
	{
		MeshComponent->SetMaterial(0, BoltMaterialFinder.Object);
	}

	// Straight-line flight, no gravity, no bounce — an energy bolt
	ProjectileMovement = CreateDefaultSubobject<UProjectileMovementComponent>(TEXT("ProjectileMovement"));
	ProjectileMovement->SetUpdatedComponent(CollisionComponent);
	ProjectileMovement->InitialSpeed = 3000.0f;
	ProjectileMovement->MaxSpeed = 3000.0f;
	ProjectileMovement->bRotationFollowsVelocity = true;
	ProjectileMovement->bShouldBounce = false;
	ProjectileMovement->ProjectileGravityScale = 0.0f;

	// Clean up if it never hits anything
	InitialLifeSpan = 5.0f;
}

void ARPGProjectile::LaunchInDirection(const FVector& ShootDirection)
{
	if (ProjectileMovement)
	{
		ProjectileMovement->Velocity = ShootDirection.GetSafeNormal() * ProjectileMovement->InitialSpeed;
	}
}

void ARPGProjectile::OnHit(UPrimitiveComponent* HitComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, FVector NormalImpulse, const FHitResult& Hit)
{
	// Pass harmlessly through the shooter and self
	if (!OtherActor || OtherActor == this || OtherActor == InstigatorActor)
	{
		return;
	}

	const bool bHitValidTarget = ApplyEffectsToTarget(OtherActor);
	OnProjectileImpact(Hit, bHitValidTarget);
	Destroy();
}

bool ARPGProjectile::ApplyEffectsToTarget(AActor* TargetActor)
{
	UAbilitySystemComponent* TargetASC = UAbilitySystemBlueprintLibrary::GetAbilitySystemComponent(TargetActor);
	if (!TargetASC)
	{
		return false;
	}

	bool bAppliedAny = false;
	for (const FGameplayEffectSpecHandle& SpecHandle : GameplayEffectSpecsToApply)
	{
		if (SpecHandle.IsValid())
		{
			const FActiveGameplayEffectHandle AppliedHandle = TargetASC->ApplyGameplayEffectSpecToSelf(*SpecHandle.Data.Get());
			bAppliedAny |= AppliedHandle.WasSuccessfullyApplied();
		}
	}
	return bAppliedAny;
}
