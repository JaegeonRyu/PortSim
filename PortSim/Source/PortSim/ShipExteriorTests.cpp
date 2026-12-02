#if WITH_DEV_AUTOMATION_TESTS
#include "PortShipActor.h"
#include "PortContainerActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "TerminalLayout.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FShipExteriorTest,"PortSim.ShipStowage.HMMSkyExterior",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FShipExteriorTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true).RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!TestNotNull(TEXT("Ship world"),World))return false;
    auto* Ship=World->SpawnActor<APortShipActor>();
    TArray<UStaticMeshComponent*> Parts;Ship->GetComponents(Parts);
    auto Find=[&](const TCHAR* Name)->UStaticMeshComponent*{for(auto* P:Parts)if(P->GetName()==Name)return P;return nullptr;};
    auto* Hull=Find(TEXT("ShipHull"));auto* Deck=Find(TEXT("ShipDeck"));auto* Exterior=Find(TEXT("HMMSkyExterior"));
    if(TestNotNull(TEXT("Legacy hull datum"),Hull)&&TestNotNull(TEXT("Legacy deck"),Deck)&&TestNotNull(TEXT("New exterior"),Exterior))
    {
        TestTrue(TEXT("Original hull centre and dimensions retained"),Hull->GetRelativeLocation().Equals(FVector(-1400,0,-95),.001)&&Hull->GetRelativeScale3D().Equals(FVector(45,282,5.5),.001));
        TestTrue(TEXT("Deck top and collision retained"),Deck->GetRelativeLocation().Equals(FVector(0,0,190)+FVector(-1400,0,0),.001)&&Deck->GetRelativeScale3D().Equals(FVector(44,280,.2),.001)&&Deck->GetCollisionEnabled()!=ECollisionEnabled::NoCollision);
        int32 Placeholders=0;
        for(auto* P:Parts)if(P->GetName().StartsWith(TEXT("Ship"))){++Placeholders;TestFalse(TEXT("Old blockout is hidden"),P->IsVisible());}
        TestEqual(TEXT("All nine legacy physical parts retained"),Placeholders,9);
        TestTrue(TEXT("Exterior follows original root and does not enter sensor/cargo collision"),Exterior->GetAttachParent()==Ship->GetRootComponent()&&Exterior->IsVisible()&&Exterior->GetCollisionEnabled()==ECollisionEnabled::NoCollision);
        TestTrue(TEXT("Authored palette protected"),Exterior->ComponentHasTag(TEXT("PortSim.AuthoredExterior")));
        auto* Mesh=Exterior->GetStaticMesh().Get();
        if(TestNotNull(TEXT("Imported ship mesh"),Mesh))
        {TestTrue(TEXT("Ship render budget"),Mesh->GetNumTriangles(0)<3000);TestEqual(TEXT("Four LODs"),Mesh->GetNumLODs(),4);
         TestTrue(TEXT("HMM vessel is the active asset"),Mesh->GetPathName().Contains(TEXT("/HMMSky/SM_HMMSky")));
         TestTrue(TEXT("Reversed exterior keeps the centreline and has its bow at -Y"),FMath::Abs(Mesh->GetBounds().Origin.X+1400)<2 && Mesh->GetBounds().Origin.Y<-160 && Mesh->GetBounds().Origin.Y>-200);}
        auto* Cargo=World->SpawnActor<APortContainerActor>();Cargo->GetBody()->SetSimulatePhysics(false);
        Cargo->AttachToActor(Ship,FAttachmentTransformRules::KeepRelativeTransform);Cargo->SetActorRelativeLocation(FVector(-1400,0,329.5));
        const FTransform Pose(FRotator(3,7,5),FVector(-1800,5000,250),FVector(1,TerminalLayout::VesselLengthM/285.f,1));
        Ship->SetActorTransform(Pose,false,nullptr,ETeleportType::TeleportPhysics);
        TestTrue(TEXT("Existing length fit and sea motion apply to exterior once"),Exterior->GetComponentTransform().Equals(Ship->GetActorTransform(),.001));
        TestTrue(TEXT("Attached cargo follows the existing deck frame"),Cargo->GetActorLocation().Equals(Pose.TransformPosition(FVector(-1400,0,329.5)),.001));
        TestTrue(TEXT("Hull centreline moves without a new pivot"),Hull->GetComponentLocation().Equals(Pose.TransformPosition(FVector(-1400,0,-95)),.001));
    }
    World->DestroyWorld(false);return !HasAnyErrors();
}
#endif
