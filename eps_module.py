"""
eps_module.py
Subpart 3: 3U CubeSat Electrical Power System (EPS)
Models deployable + side solar power generation and 40 Wh Li-ion battery SoC.
"""
import numpy as np
from config import (
    E_BAT_MAX_WH, P_MAIN_SOLAR, P_SIDE_SOLAR, ETA_CHARGE, ETA_DISCHARGE
)


def compute_solar_power(cos_subsolar, in_eclipse, sun_pointing=False):
    """Computes instantaneous solar array output power (Watts)."""
    if in_eclipse:
        return 0.0
    if sun_pointing:
        # Active Eco-Slew aligns deployable solar panel normal toward Sun
        return P_MAIN_SOLAR * 0.96

    # Standard Nadir pointing: +Z panel faces radially outward
    cos_inc = max(0.0, cos_subsolar)
    side_factor = np.sqrt(max(0.0, 1.0 - cos_subsolar**2))
    return P_MAIN_SOLAR * cos_inc + P_SIDE_SOLAR * side_factor


def update_battery(e_bat_wh, p_gen_w, p_load_w, dt_s):
    """Updates battery stored energy (Wh) and State of Charge (%)."""
    dt_hr = dt_s / 3600.0
    net_power = p_gen_w - p_load_w

    if net_power >= 0.0:
        e_bat_wh += net_power * ETA_CHARGE * dt_hr
    else:
        e_bat_wh += (net_power / ETA_DISCHARGE) * dt_hr

    e_bat_wh = float(np.clip(e_bat_wh, 0.0, E_BAT_MAX_WH))
    soc_pct = 100.0 * e_bat_wh / E_BAT_MAX_WH
    return e_bat_wh, soc_pct


if __name__ == "__main__":
    p_nadir = compute_solar_power(cos_subsolar=0.2, in_eclipse=False, sun_pointing=False)
    p_slew = compute_solar_power(cos_subsolar=0.2, in_eclipse=False, sun_pointing=True)
    e_next, soc_next = update_battery(e_bat_wh=30.0, p_gen_w=p_slew, p_load_w=5.0, dt_s=600.0)
    print(f"[EPS Module Test] Twilight Nadir Gen: {p_nadir:.2f} W | Eco-Slew Gen: {p_slew:.2f} W")
    print(f"[EPS Module Test] After 10 min charging -> Energy: {e_next:.2f} Wh ({soc_next:.1f}% SoC)")
