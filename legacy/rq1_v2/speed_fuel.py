"""Speed -> relative CO2 (fuel) per km for light-duty vehicles. Shared by L2 (allocation) and L4 (scenarios).

Source: Barth, M. & Boriboonsomsin, K. (2008). Real-world carbon dioxide impacts of traffic congestion.
Transportation Research Record 2058, 163-171. doi:10.3141/2058-20.
Their real-world fit (CMEM-modelled emissions on real-world driving patterns, light-duty fleet), x = average speed in mph:
    ln(CO2 g/mile) = 7.613534994965560 - 0.138565467462594 x + 0.003915102063854 x^2
                     - 0.000049451361017 x^3 + 0.000000238630156 x^4
The curve is U-shaped: high at low (congested) speed, a minimum near 72-80 km/h, rising again at high speed.
We use only its SHAPE, normalised to 1.0 at 50 km/h. The absolute level comes from fuel sales (L1), so in L2 the
curve only redistributes road CO2 in space; it changes totals only in L4 scenarios.
ASSUMPTION: a US light-duty curve describes the shape for Tehran's petrol/CNG fleet. Speeds are clipped to
8-130 km/h because the polynomial was fitted roughly in that range.
"""
import numpy as np

_C = (7.613534994965560, -0.138565467462594, 0.003915102063854, -0.000049451361017, 0.000000238630156)
V_MIN, V_MAX, V_REF = 8.0, 130.0, 50.0


def co2_g_per_km(v_kmh):
    x = np.clip(np.asarray(v_kmh, dtype=float), V_MIN, V_MAX) / 1.609344
    ln = _C[0] + _C[1] * x + _C[2] * x ** 2 + _C[3] * x ** 3 + _C[4] * x ** 4
    return np.exp(ln) / 1.609344


_REF = float(co2_g_per_km(V_REF))


def fuel_rel(v_kmh):
    """Relative CO2 per km, = 1 at 50 km/h."""
    return co2_g_per_km(v_kmh) / _REF


if __name__ == "__main__":
    for v in (8, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 120):
        print(f"{v:4d} km/h  {co2_g_per_km(v):6.0f} g/km  rel {fuel_rel(v):.2f}")
