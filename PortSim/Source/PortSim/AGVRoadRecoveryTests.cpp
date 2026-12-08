#if WITH_DEV_AUTOMATION_TESTS
#include "PortSiteLogistics.h"
#include "PortAGVActor.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Misc/ScopeExit.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FAGVRoadRecoveryTest,"PortSim.Traffic.ProgressAndRecovery",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FAGVRoadRecoveryTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    ON_SCOPE_EXIT { World->DestroyWorld(false); };
    auto* Site=World->SpawnActor<APortSiteLogistics>();
    auto* V=World->SpawnActor<APortAGVActor>(); V->InitializeVehicle(100);
    Site->LaneCount=9; Site->Vehicles={V}; Site->TrafficVehicles={V}; Site->Jobs.SetNum(1);
    auto& Job=Site->Jobs[0]; Job.Stage=6;
    Job.RouteStart=FVector(8000,50000,0); Job.bRouteStartValid=true;
    Job.Route={FVector(10000,50000,0),FVector(14000,50000,0),FVector(16000,50000,0)};
    V->ResetVehicle(Job.RouteStart); V->SetActorRotation(FRotator(0,-90,0));
    V->SetFMSCommand(Job.Route[0],0,Job.Route.Num(),false);
    Job.RoadProgressWaypoint=0; Job.RoadBestDistance=2000; Job.RoadProgressAt=0;
    const FBox Blocked(FVector(9800,49700,-250),FVector(10300,50300,250));
    Site->RoadReservations.Add(999,{Blocked}); Site->ReservationIndex.Set(999,{Blocked});
    Site->TrafficClock=200; Site->BeginTrafficFrame();
    Site->Drive(0,.05f);
    TestFalse(TEXT("Fresh admission denial after 200s is a queue, not a drive failure"),Site->IncidentRouteWaiting.Contains(0));
    TestEqual(TEXT("Road admission identifies its actual blocker"),Site->RoadBlockers.FindRef(100),999);
    const auto WaitingPose=V->GetActorTransform();
    Site->TrafficClock=500; Site->BeginTrafficFrame(); Site->Drive(0,.05f);
    TestTrue(TEXT("Long traffic wait does not move the vehicle"),V->GetActorTransform().Equals(WaitingPose));
    TestTrue(TEXT("Long traffic wait retains its job without isolation"),Job.LocalHold.IsEmpty());
    Site->RoadReservations.Remove(999); Site->ReservationIndex.Remove(999);
    Site->TrafficClock+=.05; Site->BeginTrafficFrame(); Site->Drive(0,.05f);
    TestTrue(TEXT("Released queue resumes real movement"),V->GetActorLocation().X>WaitingPose.GetLocation().X);
    TestFalse(TEXT("Queue release cannot inherit a stale 120s timeout"),Site->IncidentRouteWaiting.Contains(0));
    TestTrue(TEXT("Resumed movement retains normal road admission"),Site->RoadReservations.Contains(100));

    // Free driving that does not improve its target distance is still detected.
    Site->RoadBlockers.Remove(100); V->SetFMSHold(false);
    Job.RoadProgressWaypoint=Job.Waypoint; Job.RoadProgressAt=Site->TrafficClock;
    Job.RoadBestDistance=FVector::Dist2D(V->GetActorLocation(),Job.Route[Job.Waypoint])-1.;
    Site->TrafficClock+=121; Site->BeginTrafficFrame(); Site->Drive(0,.05f);
    TestTrue(TEXT("A genuine unheld progress failure is isolated"),Site->IncidentRouteWaiting.Contains(0));
    TestTrue(TEXT("Isolation records the cause"),Job.LocalHold.Contains(TEXT("no progress")));
    TestTrue(TEXT("Isolation clears the obsolete route"),Job.Route.IsEmpty());
    FString Error;
    TestTrue(TEXT("Actual isolation is a valid guarded recovery wait"),Site->ValidateRoadRecoveryWait(0,Error));
    const auto IsolatedPose=V->GetActorTransform();
    Site->Drive(0,.05f);
    TestTrue(TEXT("Retry timer does not teleport or move a waiting vehicle"),V->GetActorTransform().Equals(IsolatedPose));
    V->Speed=1;
    TestFalse(TEXT("A moving recovery vehicle is rejected"),Site->ValidateRoadRecoveryWait(0,Error));
    V->Speed=0; V->Sensors.bFMSHold=false;
    TestFalse(TEXT("Recovery requires the FMS stop interlock"),Site->ValidateRoadRecoveryWait(0,Error));
    V->Sensors.bFMSHold=true; V->bIncidentRoadHold=false;
    TestFalse(TEXT("Recovery requires the incident road hold"),Site->ValidateRoadRecoveryWait(0,Error));
    V->bIncidentRoadHold=true; Site->RoadReservations.Add(100,{Blocked});
    TestFalse(TEXT("Recovery cannot retain future road claims"),Site->ValidateRoadRecoveryWait(0,Error));
    Site->RoadReservations.Remove(100); Site->IncidentNextRouteAttempt.Remove(0);
    TestFalse(TEXT("An empty route alone is not a scheduled recovery"),Site->ValidateRoadRecoveryWait(0,Error));
    Site->IncidentNextRouteAttempt.Add(0,5); Job.Stage=2;
    TestFalse(TEXT("A crane handover phase cannot use a road recovery exception"),Site->ValidateRoadRecoveryWait(0,Error));
    Job.Stage=7;
    TestTrue(TEXT("An empty STS queue approach may recover safely"),Site->ValidateRoadRecoveryWait(0,Error));
    Job.Stage=5;
    TestTrue(TEXT("An empty return may recover safely"),Site->ValidateRoadRecoveryWait(0,Error));
    Job.ExportIndex=0; Job.Stage=3;
    TestTrue(TEXT("Export yard approach may recover safely"),Site->ValidateRoadRecoveryWait(0,Error));
    Job.Stage=FSiteTransfer::ReturnToStandby;
    TestTrue(TEXT("Completed export return may recover safely"),Site->ValidateRoadRecoveryWait(0,Error));
    Job.Stage=0;
    TestFalse(TEXT("An idle export phase is not driving recovery"),Site->ValidateRoadRecoveryWait(0,Error));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FAGVRoadReopeningTest,"PortSim.Traffic.RoadReopeningResumesWaitingAGVs",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FAGVRoadReopeningTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    ON_SCOPE_EXIT { World->DestroyWorld(false); };
    auto* Site=World->SpawnActor<APortSiteLogistics>();
    Site->LaneCount=9;
    Site->IncidentClock=20.;
    const TArray<FVector> Positions={FVector(12500,50000,0),FVector(8000,50000,0),FVector(8000,52000,0),
        FVector(8000,55000,0),FVector(8000,60000,0),FVector(8000,62500,0)};
    Site->Jobs.SetNum(Positions.Num());
    for(int32 Lane=0;Lane<Positions.Num();++Lane)
    {
        auto* Vehicle=World->SpawnActor<APortAGVActor>();
        Vehicle->InitializeVehicle(100+Lane);
        Vehicle->ResetVehicle(Positions[Lane]);
        Vehicle->SetActorRotation(FRotator(0,-90,0));
        Site->Vehicles.Add(Vehicle);
        Site->TrafficVehicles.Add(Vehicle);
    }
    auto* Repairing=Site->Vehicles[0].Get();
    auto* Approaching=Site->Vehicles[1].Get();
    auto& Approach=Site->Jobs[1];
    const FVector Target(10000,50000,0);
    Approach.Stage=6;
    Approach.Route={Target};
    Approach.RouteStart=Positions[1]; Approach.bRouteStartValid=true;
    Site->SetAGVIncidentDriveFailure(0,true,12.,20.);
    Site->SetAGVIncidentDriveFailure(4,true,1.,100.);
    TestTrue(TEXT("The approaching AGV stops for the control margin"),
        Site->HoldForIncidentRoad(1,Positions[1],Target,.05f));

    Site->Jobs[2].Stage=7;
    Site->Jobs[2].IncidentRoadCause=Repairing->GetName();
    Site->Jobs[2].bWaitForIncidentAtBay=true;
    Site->QueueRoadRecovery(2);
    Site->Jobs[3].Stage=7;
    Site->QueueRoadRecovery(3);
    Site->RoadBlockers.Add(103,102);
    Site->Jobs[5].Stage=7;
    Site->Jobs[5].IncidentRoadCause=Site->Vehicles[4]->GetName();
    Site->QueueRoadRecovery(5);
    const double UnrelatedRetry=Site->IncidentNextRouteAttempt.FindRef(5);

    Site->SetAGVIncidentDriveFailure(0,false,0.,0.);
    Site->RefreshAGVIncidentControl();
    TestEqual(TEXT("The directly affected AGV retries immediately"),Site->IncidentNextRouteAttempt.FindRef(2),Site->IncidentClock);
    TestEqual(TEXT("The queue behind the affected AGV also retries immediately"),Site->IncidentNextRouteAttempt.FindRef(3),Site->IncidentClock);
    TestFalse(TEXT("A released bay no longer waits for the old closure"),Site->Jobs[2].bWaitForIncidentAtBay);
    TestTrue(TEXT("A vehicle without a new route remains stopped"),Site->Vehicles[2]->Sensors.bFMSHold && Site->Vehicles[2]->bIncidentRoadHold);
    TestEqual(TEXT("The second closure remains active"),Site->IncidentRoadClosures.Num(),1);
    TestEqual(TEXT("Waits for the second closure keep their retry schedule"),Site->IncidentNextRouteAttempt.FindRef(5),UnrelatedRetry);
    TestTrue(TEXT("Waits for the second closure stay held"),Site->Vehicles[5]->bIncidentRoadHold && Site->Vehicles[5]->Sensors.bFMSHold);
    TestTrue(TEXT("The reopened lane retains a valid route and waits for normal road admission"),
        Approach.Route==TArray<FVector>{Target} && !Approaching->bIncidentRoadHold && Approaching->Sensors.bFMSHold);

    // A repaired chassis can still block the lane by physically occupying it.
    Repairing->SetActorLocation(Target);
    Site->BeginTrafficFrame(); Site->Drive(1,.05f);
    TestTrue(TEXT("Reopening does not bypass a physical blocker"),Approaching->GetActorLocation().Equals(Positions[1]));
    Repairing->SetActorLocation(FVector(40000,50000,0));
    Site->BeginTrafficFrame(); Site->Drive(1,.05f);
    TestTrue(TEXT("The waiting AGV resumes driving after normal road admission"),Approaching->GetActorLocation().X>Positions[1].X);
    return true;
}
#endif
