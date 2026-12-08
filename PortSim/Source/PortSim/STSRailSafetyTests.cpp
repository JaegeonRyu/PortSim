#if WITH_DEV_AUTOMATION_TESTS
#include "PortWorkingCrane.h"
#include "PortSiteLogistics.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Misc/Paths.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FSTSRailSafetyTest,"PortSim.STS.RailAntiCollision",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FSTSRailSafetyTest::RunTest(const FString& Parameters)
{
    FSTSOperatingProfile Profile;
    if(!TestTrue(TEXT("STS profile loads"),Profile.Load(FPaths::ProjectDir()/TEXT("../Document/STS/STS_ReferenceData.json"),
        FPaths::ProjectConfigDir()/TEXT("STS_Simulation.json")))) return false;
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    auto* Site=World->SpawnActor<APortSiteLogistics>(); Site->LaneCount=9;Site->YardCraneCount=0;
    auto Spawn=[&](int32 ID,double Y)
    {
        auto* Crane=World->SpawnActor<APortWorkingCrane>(FVector(1200,Y,0),FRotator::ZeroRotator);
        Crane->SetSTSProfile(Profile);
        Crane->Configure(ID,true,FVector(-1600,Y,500),FVector(5000,Y,349.5),false);
        Site->Equipment.Add(Crane);return Crane;
    };
    auto* A=Spawn(1,0);auto* B=Spawn(2,7000);
    A->SampleSTS(true);
    TestTrue(TEXT("Idle STS samples an independent valid rail sensor"),A->Observation.bRailSensorValid);
    TestTrue(TEXT("Outside sensor range reports no target"),A->Observation.CraneDistance<0);
    TestTrue(TEXT("Normal operation rejects crossing the neighbouring crane even without a recovery fault"),
        !Site->CanSTSGantryMove(A,6500));
    TestTrue(TEXT("Normal operation permits a separated rail position"),Site->CanSTSGantryMove(A,1000));
    B->Head.Y=-4800;
    A->SampleSTS(true);B->SampleSTS(true);
    TestFalse(TEXT("Nearby idle crane makes clearance false"),A->Observation.bRailClear);
    TestTrue(TEXT("Sensor measures mesh-edge clearance rather than cargo distance"),A->Observation.CraneDistance==0);
    TestFalse(TEXT("Positive-direction approach is interlocked"),A->STSRailMoveClear(1,100));
    TestFalse(TEXT("Opposite scanner also blocks approaching from the north"),B->STSRailMoveClear(B->Head.Y-1,-100));
    TestTrue(TEXT("A separated direction remains available to leave a tight gap"),A->STSRailMoveClear(-1,-10));
    A->SimulationTime+=Profile.SensorMaxAge+.01;
    TestFalse(TEXT("Stale rail observations fail closed"),A->STSRailMoveClear(-1,-10));
    A->FogVisibilityMeters=10;A->SampleSTS(true);
    TestFalse(TEXT("Fog shorter than the safety horizon invalidates clearance"),A->Observation.bRailSensorValid);
    TestFalse(TEXT("Insufficient visible range inhibits travel"),A->STSRailMoveClear(-1,-10));
    A->FogVisibilityMeters=100000;A->STSRailHalfSpan=1800;B->STSRailHalfSpan=1800;
    B->Head.Y=-3500;A->SampleSTS(true);
    TestFalse(TEXT("Wide exterior meshes enlarge the interlock beyond the legacy 25 m"),A->STSRailMoveClear(1,10));
    // Exercise the actual horizontal plant integration, not just its predicate.
    // The former I==1 guard lived in the vertical-only (I==2) branch.
    auto* Moving=World->SpawnActor<APortWorkingCrane>(FVector(100000,0,0),FRotator::ZeroRotator);
    auto* Stationary=World->SpawnActor<APortWorkingCrane>(FVector(100000,6500,0),FRotator::ZeroRotator);
    Moving->SetSTSProfile(Profile);Stationary->SetSTSProfile(Profile);
    Moving->Configure(3,true,FVector(100000,0,500),FVector(100000,6000,349.5));
    Stationary->Configure(4,true,FVector(100000,6500,500),FVector(100000,500,349.5));
    Moving->Stage=Stationary->Stage=1;
    bool Held=false,OtherHeld=false,Separated=true;
    for(int32 Step=0;Step<60*80;++Step)
    {
        Moving->SimulationTime+=1./60.; Moving->SampleSTS();
        Stationary->SimulationTime+=1./60.; Stationary->SampleSTS();
        Moving->MoveSTS(FVector(Moving->Head.X,6000,Moving->SafeZ),1.f/60);
        Stationary->MoveSTS(FVector(Stationary->Head.X,-6000,Stationary->SafeZ),1.f/60);
        Held|=Moving->bRailSafetyHold;
        OtherHeld|=Stationary->bRailSafetyHold;
        Separated &= Stationary->GantryWorldY()-Moving->GantryWorldY()>=Moving->STSSeparationCm(*Stationary);
    }
    TestTrue(TEXT("Actual gantry drive moved toward the neighbour"),Moving->Head.Y>1000);
    TestTrue(TEXT("Actual gantry integration activates the rail hold"),Held);
    TestTrue(TEXT("The opposing moving crane also brakes"),OtherHeld);
    TestTrue(TEXT("Every physical substep retains separation"),Separated);
    TestTrue(TEXT("Holding the rail does not drop or fault either load"),Moving->Fault.IsEmpty() && Stationary->Fault.IsEmpty());
    World->DestroyWorld(false);return true;
}
#endif
