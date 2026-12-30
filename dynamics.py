"""Diagnostic models. Distances in km, velocities in km/s, times in seconds."""
from math import exp,expm1,cos,pi,sin
from statistics import mean

def wind_path(t, initial, tau, wind, comet, axis):
    """Projected displacement under linear relaxation toward relative wind.

    wind and comet must be heliocentric Cartesian vectors in the same frame.
    axis is a unit vector on the sky in this frame. A phenomenological
    relaxation time does not describe magnetic-field dynamics.
    """
    if any(len(v)!=3 for v in (wind,comet,axis)) or abs(sum(x*x for x in axis)-1)>1e-8:
        raise ValueError("Provide 3D vectors and a normalized on-sky axis")
    if t<0 or tau<=0:
        raise ValueError("Invalid elapsed or relaxation time")
    target=sum((w-c)*a for w,c,a in zip(wind,comet,axis))
    return target*t-(initial-target)*tau*expm1(-t/tau)

def spiral(t,radius,period,expansion,phase=0):
    """Face-on jet. phase in radians, positive rotation counterclockwise."""
    if min(expansion,period)<=0 or radius<0:
        raise ValueError("Check expansion, period and radius")
    theta=phase+2*pi*(t-radius/expansion)/period
    return radius*cos(theta),radius*sin(theta)

def recurrence(times,profiles,periods,tolerance):
    """Compare equal-radius angular profiles one cycle apart.

    Return Pearson correlation and pair count for every proposed period.
    Adjacent pairs need not be statistically independent. Test aliases on
    separate nights before inferring any rotation period.
    """
    if len(times)!=len(profiles) or not profiles or tolerance<=0:
        raise ValueError("Check profiles, times and tolerance")
    unit=[]
    for p in profiles:
        if len(p)!=len(profiles[0]):
            raise ValueError("Inconsistent angular sampling")
        m=mean(p)
        norm=sum((x-m)**2 for x in p)**0.5
        if not norm:
            raise ValueError("Constant angular profile")
        unit.append([(x-m)/norm for x in p])
    for period in periods:
        if period<=tolerance:
            raise ValueError("Period must exceed tolerance")
        pairs=[sum(a*b for a,b in zip(unit[i],unit[j]))
               for i,t in enumerate(times) for j in range(i)
               if abs(abs(t-times[j])-period)<=tolerance]
        yield period,len(pairs),mean(pairs) if pairs else None
