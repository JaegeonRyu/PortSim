#if WITH_DEV_AUTOMATION_TESTS
#include "PortSiteLogistics.h"
#include "PortContainerActor.h"
#include "PortWorkingCrane.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Misc/Paths.h"
#include "Misc/ScopeExit.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FValidationRulesTest,"PortSim.Validation.PreparedSTSAndDeferredShipCargo",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FValidationRulesTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    ON_SCOPE_EXIT { World->DestroyWorld(false); };
    auto* Site=World->SpawnActor<APortSiteLogistics>(); Site->LaneCount=9;
    Site->AddShipCargo(FVector(-20000,0,1000),0);
    auto* Cargo=Site->Manifest[0].Actor.Get();
    FString Error;
    TestTrue(TEXT("An unsampled booked box is valid"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    TArray<FPortVesselMotion> Motions; Motions.SetNum(1);
    TArray<FVector> Pivots={FVector::ZeroVector}; FPortSeaState Sea; Sea.bSeaMotionEnabled=true;
    Site->SetVesselMotions(Motions,Pivots,Sea); Site->ApplyVesselMotions(.1f);
    const auto BasePose=Cargo->GetActorTransform();
    Motions[0].TranslationCentimeters=FVector(100,0,0);
    Site->SetVesselMotions(Motions,Pivots,Sea); Site->ApplyVesselMotions(.1f);
    TestTrue(TEXT("Deferred collider is valid despite a 100cm current vessel offset"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    TestTrue(TEXT("Validation does not synchronize every pending box"),Cargo->GetActorTransform().Equals(BasePose));
    Site->UpdateCargoMotion(Cargo); Cargo->ApplySecuredMotionFraction(.25);
    const auto SamplePose=Cargo->GetActorTransform();
    TestFalse(TEXT("Sensor sample differs from the current frame endpoint"),SamplePose.Equals(BasePose));
    TestTrue(TEXT("A partial sensor sample is valid at its own time"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    Motions[0].TranslationCentimeters=FVector(200,0,0);
    Site->SetVesselMotions(Motions,Pivots,Sea); Site->ApplyVesselMotions(.1f);
    Site->UpdateCargoMotion(Cargo); // Queue a new frame without applying it.
    TestTrue(TEXT("Queued motion preserves the last physical reference"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    Cargo->AddActorWorldOffset(FVector(0,0,1));
    TestFalse(TEXT("Uncommanded 1cm physical drift is still rejected"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    Cargo->SetActorTransform(SamplePose);
    Cargo->SetActorRotation(FRotator(0,30,0));
    TestFalse(TEXT("Uncommanded rotation is still rejected"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    Cargo->SetActorTransform(SamplePose);
    Cargo->SetLocationOwner(ECargoOwner::AGV);
    TestFalse(TEXT("Incorrect cargo ownership is still rejected"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    Cargo->SetLocationOwner(ECargoOwner::Ship);
    Cargo->GetBody()->SetSimulatePhysics(true);
    TestFalse(TEXT("Unsecured physics cargo is still rejected"),Site->ValidateSecuredShipCargo(Site->Manifest[0],Error));
    Cargo->GetBody()->SetSimulatePhysics(false); Cargo->SetActorTransform(SamplePose);

    auto* Crane=World->SpawnActor<APortWorkingCrane>();
    FSTSOperatingProfile Profile;
    if(!TestTrue(TEXT("STS reference loads"),Profile.Load(FPaths::ProjectDir()/TEXT("../Document/STS/STS_ReferenceData.json"),
        FPaths::ProjectConfigDir()/TEXT("STS_Simulation.json")))) return false;
    Crane->SetSTSProfile(Profile);
    Crane->Configure(1,true,FVector(-2800,0,569.5),FVector(2800,0,349.5),false);
    TestTrue(TEXT("Prefetch has a real crane job"),Crane->AssignCargo(Cargo,FVector(-2800,0,569.5),FVector(2800,0,349.5),false,false));
    Crane->SetDestinationReady(false); Crane->Stage=5;
    Site->YardCraneCount=0; Site->Equipment={Crane}; Site->Yard.SetNum(1);
    Site->PreparedCargo={0}; Site->PreparedStarted={true}; Site->Manifest[0].State=1; Site->Manifest[0].PlannedSlot=0;
    TestTrue(TEXT("Controller really waits for AGV"),Crane->IsWaitingForAGV());
    TestTrue(TEXT("Stage 5 pre-work waiting is admitted"),Site->HasPreparedSTSAdmission(0));
    Crane->SetDestinationReady(true);
    TestFalse(TEXT("Destination-ready work cannot bypass AGV ownership"),Site->HasPreparedSTSAdmission(0));
    Crane->SetDestinationReady(false); Crane->Stage=6;
    TestFalse(TEXT("Release/retraction cannot use pre-work admission"),Site->HasPreparedSTSAdmission(0));
    Crane->Stage=5; Site->PreparedStarted[0]=false;
    TestFalse(TEXT("Unstarted prefetch is rejected"),Site->HasPreparedSTSAdmission(0));
    Site->PreparedStarted[0]=true; Site->Manifest[0].PlannedSlot=INDEX_NONE;
    TestFalse(TEXT("Unreserved yard destination is rejected"),Site->HasPreparedSTSAdmission(0));
    Site->Manifest[0].PlannedSlot=0; Site->Manifest[0].State=0;
    TestFalse(TEXT("A booking not in transfer is rejected"),Site->HasPreparedSTSAdmission(0));
    return true;
}
#endif
