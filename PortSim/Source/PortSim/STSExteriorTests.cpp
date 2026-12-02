#if WITH_DEV_AUTOMATION_TESTS
#include "PortWorkingCrane.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Misc/Paths.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSTSExteriorTest,"PortSim.STS.ExteriorAttachments",EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSTSExteriorTest::RunTest(const FString& Parameters)
{
    FSTSOperatingProfile Profile;
    if(!TestTrue(TEXT("Load STS profile"),Profile.Load(FPaths::ProjectDir()/TEXT("../Document/STS/STS_ReferenceData.json"),FPaths::ProjectConfigDir()/TEXT("STS_Simulation.json")))) return false;
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true).RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    if(!TestNotNull(TEXT("STS world"),World)) return false;
    // Check both the actual profile and independently changed span/reach datums.
    for(int Variant=0;Variant<2;++Variant)
    {
        if(Variant){Profile.RailGauge=4000;Profile.Outreach=7000;Profile.Backreach=2200;Profile.BeamHeight=5500;}
        auto* Crane=World->SpawnActor<APortWorkingCrane>();Crane->SetSTSProfile(Profile);
        Crane->Configure(101+Variant,true,FVector(-400,0,350),FVector(500,0,350),false);
        TArray<UStaticMeshComponent*> Parts;Crane->GetComponents<UStaticMeshComponent>(Parts);
        auto Find=[&](const TCHAR* Name)->UStaticMeshComponent*{for(auto* P:Parts) if(P->GetName()==Name)return P;return nullptr;};
        auto* Portal=Find(TEXT("DGT_STS_Portal"));auto* Water=Find(TEXT("DGT_STS_WaterBoom"));auto* Land=Find(TEXT("DGT_STS_LandBoom"));auto* Cart=Find(TEXT("DGT_STS_Trolley"));auto* Trolley=Find(TEXT("Trolley"));
        if(TestNotNull(TEXT("Portal"),Portal)&&TestNotNull(TEXT("Water boom"),Water)&&TestNotNull(TEXT("Land boom"),Land)&&TestNotNull(TEXT("Trolley visual"),Cart)&&TestNotNull(TEXT("Trolley reference"),Trolley))
        {
            for(auto* P:{Portal,Water,Land,Cart})TestTrue(TEXT("Authored exterior is loaded, visible and collision-free"),P->GetStaticMesh()!=nullptr && P->IsVisible() && P->GetCollisionEnabled()==ECollisionEnabled::NoCollision);
            const float Rail=Profile.WatersideRailX;
            TestTrue(TEXT("Portal waterside/landside datums match rails"),FMath::IsNearlyEqual(Portal->GetRelativeLocation().X,Rail,.01f)&&FMath::IsNearlyEqual(Portal->GetRelativeLocation().X+3048*Portal->GetRelativeScale3D().X,Rail+Profile.RailGauge,.01));
            TestTrue(TEXT("Boom endpoints match operational trolley limits"),FMath::IsNearlyEqual(Water->GetRelativeLocation().X-6350*Water->GetRelativeScale3D().X,Profile.MinTrolley(),.01)&&FMath::IsNearlyEqual(Land->GetRelativeLocation().X+2500*Land->GetRelativeScale3D().X,Profile.MaxTrolley(),.01));
            TestTrue(TEXT("Boom rail height follows the configured trolley height"),FMath::IsNearlyEqual(Water->GetRelativeScale3D().Z*4400,Profile.BeamHeight,.01));
            TestTrue(TEXT("Cart follows trolley without cube scaling"),Cart->GetAttachParent()==Trolley && Cart->GetComponentScale().Equals(FVector::OneVector,.001));
            const FVector Before=Cart->GetComponentLocation();Trolley->AddRelativeLocation(FVector(300,0,0));
            TestTrue(TEXT("Cart follows independent trolley motion"),Cart->GetComponentLocation().Equals(Before+FVector(300,0,0),.001));
            const FVector FrameBefore=Portal->GetComponentLocation();Crane->AddActorWorldOffset(FVector(0,400,0));
            TestTrue(TEXT("Frame follows gantry rail travel"),Portal->GetComponentLocation().Equals(FrameBefore+FVector(0,400,0),.001));
        }
        if(auto* Leg=Find(TEXT("Leg_0")))TestTrue(TEXT("Existing collision remains while placeholder hidden"),!Leg->IsVisible() && Leg->GetCollisionEnabled()!=ECollisionEnabled::NoCollision);
        for(const TCHAR* Name:{TEXT("Spreader"),TEXT("TelescopeArm_0"),TEXT("TwistLock_0"),TEXT("Rope_0")})TestNotNull(TEXT("Functional hoist and telescope parts retained"),Find(Name));
    }
    World->DestroyWorld(false);return !HasAnyErrors();
}
#endif
