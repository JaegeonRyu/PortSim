#if WITH_DEV_AUTOMATION_TESTS
#include "PortWorkingCrane.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRMGExteriorTest,"PortSim.RMG.ExteriorAttachments",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FRMGExteriorTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true).RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!TestNotNull(TEXT("RMG world"),World)) return false;
    auto* Crane=World->SpawnActor<APortWorkingCrane>();
    Crane->Configure(216,false,FVector(-500,0,350),FVector(500,0,350),false);
    TArray<UStaticMeshComponent*> Parts;Crane->GetComponents<UStaticMeshComponent>(Parts);
    auto Find=[&](const TCHAR* Name)->UStaticMeshComponent* {for(auto* P:Parts) if(P->GetName()==Name) return P;return nullptr;};
    auto* Frame=Find(TEXT("DGT_RMG_Frame"));auto* Cart=Find(TEXT("DGT_RMG_Trolley"));
    auto* Trolley=Find(TEXT("Trolley"));auto* Spreader=Find(TEXT("Spreader"));
    if(TestNotNull(TEXT("Authored frame"),Frame) && TestNotNull(TEXT("Authored trolley"),Cart) && TestNotNull(TEXT("Original trolley reference"),Trolley))
    {
        TestTrue(TEXT("Frame and cart assets loaded"),Frame->GetStaticMesh()!=nullptr && Cart->GetStaticMesh()!=nullptr);
        TestTrue(TEXT("Exterior cannot affect sensor/cargo collision"),Frame->GetCollisionEnabled()==ECollisionEnabled::NoCollision && Cart->GetCollisionEnabled()==ECollisionEnabled::NoCollision);
        TestTrue(TEXT("Frame follows gantry actor"),Frame->GetAttachParent()==Crane->GetRootComponent());
        TestTrue(TEXT("Cart follows independent trolley"),Cart->GetAttachParent()==Trolley);
        TestTrue(TEXT("Legacy trolley hidden; cart visible"),!Trolley->IsVisible() && Cart->IsVisible());
        TestTrue(TEXT("Cart does not inherit cube dimensions"),Cart->GetComponentScale().Equals(FVector::OneVector,.001));
        const FVector Before=Cart->GetComponentLocation();Trolley->AddRelativeLocation(FVector(250,0,0));
        TestTrue(TEXT("Trolley travel carries the new cart"),Cart->GetComponentLocation().Equals(Before+FVector(250,0,0),.001));
        const FVector CartBefore=Cart->GetComponentLocation(),FrameBefore=Frame->GetComponentLocation();
        Crane->AddActorWorldOffset(FVector(0,400,0));
        TestTrue(TEXT("Rail travel carries frame and cart"),Frame->GetComponentLocation().Equals(FrameBefore+FVector(0,400,0),.001) && Cart->GetComponentLocation().Equals(CartBefore+FVector(0,400,0),.001));
    }
    TestNotNull(TEXT("Spreader reference retained"),Spreader);
    if(auto* Leg=Find(TEXT("Leg_0"))) TestTrue(TEXT("Existing leg collision retained while hidden"),!Leg->IsVisible() && Leg->GetCollisionEnabled()!=ECollisionEnabled::NoCollision);
    TestNotNull(TEXT("Telescopic arm retained"),Find(TEXT("TelescopeArm_0")));
    TestNotNull(TEXT("Twistlock retained"),Find(TEXT("TwistLock_0")));
    TestNotNull(TEXT("Rope retained"),Find(TEXT("Rope_0")));
    World->DestroyWorld(false);return !HasAnyErrors();
}
#endif
