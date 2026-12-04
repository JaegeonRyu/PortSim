#if WITH_DEV_AUTOMATION_TESTS
#include "PortContainerActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Misc/ScopeExit.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FCargoMobilityTest,"PortSim.Cargo.SecuredMotionMobility",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FCargoMobilityTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    ON_SCOPE_EXIT { World->DestroyWorld(false); };
    auto* Cargo=World->SpawnActor<APortContainerActor>();
    Cargo->GetBody()->SetSimulatePhysics(false);
    Cargo->SetSecuredVesselMotion(FVector::ZeroVector,FQuat::Identity,FVector::ZeroVector,FVector::ZeroVector,FVector::ZeroVector,1.,true);
    Cargo->SetSecuredVesselMotion(FVector(100,0,0),FQuat::Identity,FVector::ZeroVector,FVector::ZeroVector,FVector::ZeroVector,1.,true);
    Cargo->GetBody()->SetMobility(EComponentMobility::Static);
    Cargo->ApplySecuredMotionFraction(1.);
    TestEqual(TEXT("An unchanged fixed pose stays static"),Cargo->GetBody()->Mobility,EComponentMobility::Static);
    Cargo->ApplySecuredMotionFraction(.5);
    TestEqual(TEXT("Sampling an earlier pose promotes the body before moving"),Cargo->GetBody()->Mobility,EComponentMobility::Movable);
    TestTrue(TEXT("The physical body reaches the requested sample"),Cargo->GetActorLocation().Equals(FVector(50,0,0),.001));
    return true;
}
#endif
