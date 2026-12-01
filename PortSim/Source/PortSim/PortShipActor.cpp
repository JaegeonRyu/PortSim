#include "PortShipActor.h"
#include "TerminalLayout.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

APortShipActor::APortShipActor()
{
    Box(TEXT("ShipHull"),RootComponent,FVector(-1400,0,-95),FVector(4500,28200,550),true)->SetVisibility(false);
    Box(TEXT("ShipDeck"),RootComponent,FVector(-1400,0,190),FVector(4400,28000,20),true)->SetVisibility(false);
    Box(TEXT("ShipBow1"),RootComponent,FVector(-1400,14350,-95),FVector(3400,500,550),true)->SetVisibility(false);
    Box(TEXT("ShipBow2"),RootComponent,FVector(-1400,14730,-95),FVector(2200,260,550),true)->SetVisibility(false);
    Box(TEXT("ShipBow3"),RootComponent,FVector(-1400,14930,-95),FVector(1000,180,550),true)->SetVisibility(false);
    Box(TEXT("ShipStern"),RootComponent,FVector(-1400,-14390,-95),FVector(4000,580,550),true)->SetVisibility(false);
    Box(TEXT("ShipBridge"),RootComponent,FVector(-1400,-13250,1230),FVector(3800,1600,2100),true)->SetVisibility(false);
    Box(TEXT("ShipBridgeWindows"),RootComponent,FVector(-1400,-13250,2200),FVector(3900,1650,110),true)->SetVisibility(false);
    Box(TEXT("ShipFunnel"),RootComponent,FVector(-1650,-13420,2480),FVector(600,620,700),true)->SetVisibility(false);
    // Existing hidden hull/deck parts remain authoritative for collisions,
    // stowage datum and motion. Only the rendered exterior is replaced.
    static ConstructorHelpers::FObjectFinder<UStaticMesh> ExteriorAsset(TEXT("/Game/PortSim/Assets/Models/HMMSky/SM_HMMSky.SM_HMMSky"));
    auto* Exterior=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HMMSkyExterior"));
    Exterior->SetupAttachment(RootComponent);Exterior->SetStaticMesh(ExteriorAsset.Object);
    Exterior->SetMobility(EComponentMobility::Movable);
    Exterior->SetCollisionEnabled(ECollisionEnabled::NoCollision);Exterior->SetGenerateOverlapEvents(false);
    Exterior->ComponentTags.Add(TEXT("PortSim.AuthoredExterior"));
    Tags.Add(TEXT("PortSim.Ship"));
}
