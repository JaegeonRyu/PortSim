#pragma once
#include "CoreMinimal.h"

struct FPortCraneProduction
{
    double Clock=0.,FirstLockAt=-1.,LastReleaseAt=-1.;
    double DelaySeconds=0.,DelayAtLastRelease=0.,OperatingSeconds=0.;
    int32 GrossMoves=0,RehandleMoves=0;
    bool MoveCounted=false,Rehandle=false;
    double GrossSeconds(bool Finished) const
    { return FirstLockAt<0.?0.:FMath::Max(0.,(Finished?LastReleaseAt:Clock)-FirstLockAt); }
    double NetSeconds(bool Finished) const
    { return FMath::Max(0.,GrossSeconds(Finished)-(Finished?DelayAtLastRelease:DelaySeconds)); }
};

// Container counts, not TEU or summed crane-hours. Simulation seconds only.
struct FPortBerthPerformance
{
    double StartedAt=-1,CompletedAt=-1;
    int32 Handled=0,Planned=0;
    double Seconds(double Now) const
    {return StartedAt<0?0:FMath::Max(0.,(CompletedAt>=0?CompletedAt:Now)-StartedAt);}
};
