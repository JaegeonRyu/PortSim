#include "PortWorkingCrane.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"

void APortWorkingCrane::BuildSTSExterior()
{
    UStaticMesh* Assets[]={
        LoadObject<UStaticMesh>(nullptr,TEXT("/Game/PortSim/Assets/Models/DGTSTS/SM_DGT_STS_Portal.SM_DGT_STS_Portal")),
        LoadObject<UStaticMesh>(nullptr,TEXT("/Game/PortSim/Assets/Models/DGTSTS/SM_DGT_STS_WaterBoom.SM_DGT_STS_WaterBoom")),
        LoadObject<UStaticMesh>(nullptr,TEXT("/Game/PortSim/Assets/Models/DGTSTS/SM_DGT_STS_LandBoom.SM_DGT_STS_LandBoom")),
        LoadObject<UStaticMesh>(nullptr,TEXT("/Game/PortSim/Assets/Models/DGTSTS/SM_DGT_STS_Trolley.SM_DGT_STS_Trolley"))};
    for(auto* Asset:Assets) if(!ensureMsgf(Asset,TEXT("DGT STS exterior asset missing"))) return;
    // Authored meshes have collision disabled. Their actual longitudinal span
    // must still participate in the independent rail anti-collision envelope.
    for(auto* Asset:Assets)
    {
        const FBox Bounds=Asset->GetBoundingBox();
        STSRailHalfSpan=FMath::Max(STSRailHalfSpan,float(FMath::Max(FMath::Abs(Bounds.Min.Y),FMath::Abs(Bounds.Max.Y))));
    }
    auto Add=[&](const TCHAR* Name,USceneComponent* Parent,UStaticMesh* Asset)
    {
        auto* Mesh=NewObject<UStaticMeshComponent>(this,Name);AddInstanceComponent(Mesh);Mesh->SetupAttachment(Parent);
        Mesh->SetStaticMesh(Asset);Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);Mesh->SetGenerateOverlapEvents(false);
        Mesh->ComponentTags.Add(TEXT("PortSim.AuthoredExterior"));Mesh->RegisterComponent();return Mesh;
    };
    const float WaterX=STSProfile.WatersideRailX,LandX=WaterX+STSProfile.RailGauge,HeightScale=BeamZ/4400.f;
    auto* Portal=Add(TEXT("DGT_STS_Portal"),RootComponent,Assets[0]);
    Portal->SetRelativeLocation(FVector(WaterX,0,0));Portal->SetRelativeScale3D(FVector(STSProfile.RailGauge/3048.f,1,HeightScale));
    auto* WaterBoom=Add(TEXT("DGT_STS_WaterBoom"),RootComponent,Assets[1]);
    WaterBoom->SetRelativeLocation(FVector(WaterX,0,0));WaterBoom->SetRelativeScale3D(FVector(STSProfile.Outreach/6350.f,1,HeightScale));
    auto* LandBoom=Add(TEXT("DGT_STS_LandBoom"),RootComponent,Assets[2]);
    LandBoom->SetRelativeLocation(FVector(LandX,0,0));LandBoom->SetRelativeScale3D(FVector(STSProfile.Backreach/2500.f,1,HeightScale));
    auto* Cart=Add(TEXT("DGT_STS_Trolley"),Trolley,Assets[3]);
    Cart->SetAbsolute(false,false,true);Cart->SetWorldScale3D(FVector::OneVector);
    for(const auto& Part:Legs) Part->SetVisibility(false);
    for(const auto& Part:Bogies) Part->SetVisibility(false);
    for(const auto& Part:Beams) Part->SetVisibility(false);
    for(const auto& Part:CrossBeams) Part->SetVisibility(false);
    Trolley->SetVisibility(false); // Child cart remains visible.
    auto* Safety=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/PortSim/Assets/Models/DGTSTS/M_STS_Safety.M_STS_Safety"));
    if(Safety){SpreaderCenter->SetMaterial(0,Safety);for(const auto& Part:SpreaderEndBeams) Part->SetMaterial(0,Safety);}
    NameLabel->SetText(FText::FromString(FString::Printf(TEXT("%03d"),CraneID)));
    NameLabel->SetRelativeLocation(FVector(WaterX+STSProfile.RailGauge*.08f,-810,BeamZ));
    NameLabel->SetRelativeRotation(FRotator(0,-90,0));NameLabel->SetWorldSize(100);
}
