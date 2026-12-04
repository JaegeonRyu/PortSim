#if WITH_DEV_AUTOMATION_TESTS
#include "PortSiteLogistics.h"
#include "PortAGVActor.h"
#include "AGVReference.h"
#include "TerminalLayout.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "Misc/ScopeExit.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FAGVCongestionAdmissionTest,"PortSim.Traffic.DepotPrestageAdmission",
    EAutomationTestFlags::EditorContext|EAutomationTestFlags::EngineFilter)
bool FAGVCongestionAdmissionTest::RunTest(const FString& Parameters)
{
    const auto Init=UWorld::InitializationValues().AllowAudioPlayback(false).CreatePhysicsScene(true)
        .RequiresHitProxies(false).CreateNavigation(false).CreateAISystem(false);
    auto* World=UWorld::CreateWorld(EWorldType::Game,false,NAME_None,nullptr,true,ERHIFeatureLevel::Num,&Init);
    ON_SCOPE_EXIT { World->DestroyWorld(false); };
    auto* Site=World->SpawnActor<APortSiteLogistics>(); Site->LaneCount=9; Site->bDepotParking=true;
    for(int32 I=0;I<3;++I)
    {
        auto* V=World->SpawnActor<APortAGVActor>(); V->InitializeVehicle(100+I);
        Site->Vehicles.Add(V); Site->Jobs.AddDefaulted(); V->ResetVehicle(Site->FleetPark(I));
    }
    Site->Jobs[0].Stage=6; // Productive pickup still leaving the depot.
    const auto StandbyPose=Site->Vehicles[1]->GetActorTransform();
    TestFalse(TEXT("Optional departure cannot overtake a productive depot pickup"),Site->CanPrestageThroughDepot(1));
    TestTrue(TEXT("Departure metering leaves the standby physically in its bay"),Site->Vehicles[1]->GetActorTransform().Equals(StandbyPose));
    Site->Vehicles[2]->ResetVehicle(FVector(12000,30000,0));
    TestTrue(TEXT("A nearby empty return can still preposition without entering the depot"),Site->CanPrestageThroughDepot(2));
    Site->Vehicles[0]->ResetVehicle(FVector(TerminalLayout::SiteCmX(TerminalLayout::AGVDepotOutboundX),
        TerminalLayout::AGVDepotAccessY-AGVReference::PhysicalHalfLengthCm-1,0));
    TestTrue(TEXT("Optional departures resume when the pickup clears the shared exit"),Site->CanPrestageThroughDepot(1));
    Site->Vehicles[0]->ResetVehicle(Site->FleetPark(0));
    Site->Jobs[0].Stage=5; Site->Jobs[0].ReturnSTS=2;
    TestFalse(TEXT("A directly returning pickup retains productive exit priority"),Site->CanPrestageThroughDepot(1));
    Site->Jobs[0].ReturnSTS=INDEX_NONE;
    TestTrue(TEXT("An ordinary parked return cannot indefinitely suppress prepositioning"),Site->CanPrestageThroughDepot(1));
    Site->Jobs[0].Stage=7; Site->Jobs[0].STS=0;
    TestFalse(TEXT("One berth does not launch several optional depot approaches together"),Site->CanPrestageThroughDepot(1,1));
    TestTrue(TEXT("Other berths retain their independent optional approach"),Site->CanPrestageThroughDepot(1,3));
    TestTrue(TEXT("Nearby returns do not consume depot departure capacity"),Site->CanPrestageThroughDepot(2,1));
    Site->Jobs[0].Stage=8;
    Site->Vehicles[0]->ResetVehicle(Site->QueueQuay(0));
    TestTrue(TEXT("A standby already in its waiting bay permits the next departure"),Site->CanPrestageThroughDepot(1,1));
    Site->Jobs[0].Stage=6; Site->bDepotParking=false;
    TestTrue(TEXT("Historical distributed parking retains its admission policy"),Site->CanPrestageThroughDepot(1));
    return true;
}
#endif
