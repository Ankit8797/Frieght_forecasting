"""Total Landed Cost (USD/t) per scenario. Quotes are HIRE-basis; bunkers are charged here once (no double counting).
If a quote is all-in, set bunker_price_usd_t = 0."""
import math
import numpy as np

def voyages(qty_t, cargo_t):
    return max(1, math.ceil(qty_t / cargo_t))

def scenario_freight(base_usd_t, bdi_now, bdi_scn, beta=1.0):
    """Scale a freight quote by the forecast BDI scenario ratio (elasticity beta). Proxy mapping, not an official relationship."""
    return base_usd_t * (np.asarray(bdi_scn, float) / bdi_now) ** beta

def tlc_components(*, fob, freight_s, vessel, port, lane_nm, wait_s, bunker_price, lightering, qty_t, ballast_factor=1.0):
    """Return dict of per-tonne component arrays (length = #scenarios)."""
    cap = vessel["cargo_capacity_t"]; n = voyages(qty_t, cap); load = min(cap, qty_t)
    laden_days = lane_nm / (vessel["speed_knots"] * 24)
    fuel_t = vessel["fuel_burn_laden_t_day"] * laden_days * (1 + ballast_factor) + vessel["fuel_burn_port_t_day"] * (load / min(vessel["discharge_rate_tpd"], port["discharge_rate_tpd"]))
    bunker = fuel_t * bunker_price / load
    dues = port["port_dues_usd_per_t"]
    lighter = port["lightering_usd_per_t"] if lightering else 0.0
    wait_s = np.asarray(wait_s, float)
    demur = wait_s * port["demurrage_usd_day"] / load
    return dict(fob=np.full_like(wait_s, fob), freight=np.asarray(freight_s, float), bunker=np.full_like(wait_s, bunker), port_dues=np.full_like(wait_s, dues),
                lightering=np.full_like(wait_s, lighter), demurrage=demur, laden_days=laden_days, voyages=n)

def tlc(comp):
    return sum(comp[k] for k in ("fob", "freight", "bunker", "port_dues", "lightering", "demurrage"))
