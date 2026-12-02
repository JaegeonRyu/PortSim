#if WITH_DEV_AUTOMATION_TESTS
#include "PortSiteLogistics.h"
#include "PortAGVActor.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Misc/ScopeExit.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FAGVLeaseBoundaryTest,"PortSim.Traffic.LeaseBoundary",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FAGVLeaseBoundaryTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    ON_SCOPE_EXIT { World->DestroyWorld(false); };
    auto* Site=World->SpawnActor<APortSiteLogistics>();
    auto* V=World->SpawnActor<APortAGVActor>();V->InitializeVehicle(100);
    Site->LaneCount=9;Site->Vehicles={V};Site->TrafficVehicles={V};Site->Jobs.SetNum(1);
    auto& Job=Site->Jobs[0];Job.Stage=7;
    Job.RouteStart=FVector(8000,50000,0);Job.bRouteStartValid=true;
    Job.Route={FVector(10000,50000,0),FVector(14000,50000,0),FVector(16000,50000,0)};
    V->ResetVehicle(Job.RouteStart);V->SetActorRotation(FRotator(0,-90,0));
    V->SetFMSCommand(Job.Route[0],0,Job.Route.Num(),false);
    // The route command is already active when a rolling chassis passes its
    // gate; installing a new command here would legitimately stop to reverse.
    V->SetActorLocation(Job.Route[0]+FVector(2,0,0));V->Speed=200;
    const FBox Current(FVector(7270,49620,-250),FVector(10730,50380,250));
    const FBox Blocked(FVector(13700,49700,-250),FVector(14300,50300,250));
    Site->RoadReservations.Add(100,{Current});Site->ReservationIndex.Set(100,{Current});
    Site->RoadTargets.Add(100,Job.Route[0]);Site->RoadReservationEndWaypoint.Add(100,0);
    Site->RoadReservations.Add(999,{Blocked});Site->ReservationIndex.Set(999,{Blocked});
    Site->BeginTrafficFrame();
    TestTrue(TEXT("Occupied downstream road is indexed"),Site->ReservationIndex.Query({Blocked}).Contains(999));
    TestFalse(TEXT("An intermediate gate does not finish the whole route"),Site->Drive(0,.05f));
    AddInfo(FString::Printf(TEXT("Lease gate: speed=%.6f waypoint=%d approved=%d segments=%d pos=%s"),V->Speed,Job.Waypoint,
        Site->RoadReservationEndWaypoint.FindRef(100),Site->RoadReservations.FindChecked(100).Num(),*V->GetActorLocation().ToCompactString()));
    TestEqual(TEXT("Crossing the gate requests admission to the next road"),Job.Waypoint,1);
    TestEqual(TEXT("Gate indexing does not itself move the vehicle"),V->Speed,200.f);
    TestTrue(TEXT("Moving vehicle retains its traversed lease"),Site->RoadReservations.Contains(100));
    TestFalse(TEXT("Blocked future road is never claimed"),Site->RoadReservations.FindChecked(100).ContainsByPredicate(
        [&](const FBox& Segment){return Segment.Intersect(Blocked);}));
    Site->BeginTrafficFrame();
    TestTrue(TEXT("Next frame still protects the moving vehicle"),Site->RoadReservations.Contains(100));
    const auto WaitingPose=V->GetActorTransform();
    Site->Drive(0,.05f);
    TestEqual(TEXT("An occupied next road stops the vehicle before entry"),V->Speed,0.f);
    TestTrue(TEXT("Rejected admission never actuates into the blocked corridor"),V->GetActorTransform().Equals(WaitingPose));
    Site->RoadReservations.Remove(999);Site->ReservationIndex.Remove(999);
    for(int32 I=0;I<10;++I){Site->BeginTrafficFrame();Site->Drive(0,.05f);}
    TestTrue(TEXT("Clearing the downstream road resumes real movement"),V->GetActorLocation().X>WaitingPose.GetLocation().X);
    TestTrue(TEXT("Resumed movement has an admitted road claim"),Site->RoadReservations.Contains(100));
    return true;
}
#endif
