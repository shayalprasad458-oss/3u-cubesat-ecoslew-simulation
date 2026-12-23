"""
ecoslew_manager.py
Subpart 5 (Innovation): Adaptive Eclipse-Aware "Eco-Slew" Mode Manager.
Couples Orbit, EPS, and Thermal modules and benchmarks Baseline vs. Eco-Slew.
"""
import numpy as np
from config import (
    E_BAT_MAX_WH, SOC_INIT, SOC_BROWNOUT, SUN_VEC_ECI,
    P_BUS_W, P_ADCS_NADIR_W, P_ADCS_SLEW_W, P_PAYLOAD_W, ORBIT_PERIOD
)
from eps_module import compute_solar_power, update_battery
from thermal_module import update_heater_state, update_temperature


def decide_baseline_action(cos_subsolar, in_eclipse, cur_soc, imaging_requested):
    """Static Nadir baseline controller with blind payload scheduling."""
    p_gen = compute_solar_power(cos_subsolar, in_eclipse, sun_pointing=False)

    if cur_soc <= SOC_BROWNOUT:
        return p_gen, 0.0, 0.5, 3, True  # Mode 3 = Emergency Brownout

    p_pay = P_PAYLOAD_W if imaging_requested else 0.0
    p_adcs = P_ADCS_NADIR_W
    op_mode = 1 if imaging_requested else 0
    return p_gen, p_pay, p_adcs, op_mode, False


def decide_ecoslew_action(cos_subsolar, in_eclipse, cur_soc, imaging_requested, eclipse_imminent):
    """
    INNOVATION: Adaptive Eco-Slew Mode Manager
      - Eclipse arc           -> Low-power inertial hold
      - High-sun imaging arc  -> Nadir pointing with predictive SoC throttling
      - Sunlit twilight arc   -> Autonomous Sun-Pointing slew (+50% solar harvest)
    """
    if in_eclipse:
        p_gen = 0.0
        p_pay = 0.0
        p_adcs = 0.8
        op_mode = 0
    elif imaging_requested:
        p_gen = compute_solar_power(cos_subsolar, in_eclipse=False, sun_pointing=False)
        p_adcs = P_ADCS_NADIR_W
        if cur_soc < 72.0:
            p_pay = 0.5 * P_PAYLOAD_W       # Smooth eco-throttling
        elif eclipse_imminent and cur_soc < 82.0:
            p_pay = 0.4 * P_PAYLOAD_W       # Pre-eclipse energy banking
        else:
            p_pay = P_PAYLOAD_W
        op_mode = 1
    else:
        # Sunlit twilight pass: slew solar arrays directly toward the Sun
        p_gen = compute_solar_power(cos_subsolar, in_eclipse=False, sun_pointing=True)
        p_pay = 0.0
        p_adcs = P_ADCS_SLEW_W
        op_mode = 2

    is_brownout = cur_soc <= SOC_BROWNOUT
    if is_brownout:
        op_mode = 3
    return p_gen, p_pay, p_adcs, op_mode, is_brownout


def run_mission_simulation(t_arr, r_arr, ecl_arr, mode="baseline"):
    """Runs the coupled Orbit + EPS + Thermal + Mode Manager simulation."""
    n = len(t_arr)
    dt_s = t_arr[1] - t_arr[0]
    dt_hr = dt_s / 3600.0
    lookahead_steps = int(600.0 / dt_s)  # 10-minute eclipse look-ahead

    soc = np.zeros(n)
    p_gen = np.zeros(n)
    p_load = np.zeros(n)
    p_payload_actual = np.zeros(n)
    temp_k = np.zeros(n)
    heater_on_hist = np.zeros(n, dtype=bool)
    op_mode_hist = np.zeros(n, dtype=int)

    e_bat = (SOC_INIT / 100.0) * E_BAT_MAX_WH
    t_sc = 285.15  # Initial temperature: +12 C
    heater_active = False
    brownout_steps = 0

    for i in range(n):
        r_hat = r_arr[i] / np.linalg.norm(r_arr[i])
        cos_subsolar = np.dot(r_hat, SUN_VEC_ECI)
        in_eclipse = ecl_arr[i]
        cur_soc = 100.0 * e_bat / E_BAT_MAX_WH

        imaging_requested = (not in_eclipse) and (cos_subsolar > 0.35)
        heater_active, p_heater = update_heater_state(t_sc, heater_active)

        if mode == "baseline":
            pg, p_pay, p_adcs, op_mode, is_bo = decide_baseline_action(
                cos_subsolar, in_eclipse, cur_soc, imaging_requested
            )
        else:
            end_idx = min(n, i + lookahead_steps)
            eclipse_imminent = np.any(ecl_arr[i:end_idx]) and (not in_eclipse)
            pg, p_pay, p_adcs, op_mode, is_bo = decide_ecoslew_action(
                cos_subsolar, in_eclipse, cur_soc, imaging_requested, eclipse_imminent
            )

        if is_bo:
            brownout_steps += 1

        # Coupled electrical + thermal step
        p_elec = P_BUS_W + p_adcs + p_pay
        pl = p_elec + p_heater
        e_bat, cur_soc_next = update_battery(e_bat, pg, pl, dt_s)
        t_sc = update_temperature(t_sc, cos_subsolar, in_eclipse, p_elec, p_heater, dt_s)

        # Log states
        soc[i] = cur_soc_next
        p_gen[i] = pg
        p_load[i] = pl
        p_payload_actual[i] = p_pay
        temp_k[i] = t_sc
        heater_on_hist[i] = heater_active
        op_mode_hist[i] = op_mode

    return {
        "soc": soc,
        "p_gen": p_gen,
        "p_load": p_load,
        "p_payload": p_payload_actual,
        "temp_c": temp_k - 273.15,
        "heater_on": heater_on_hist,
        "op_mode": op_mode_hist,
        "min_soc": np.min(soc),
        "max_dod": 100.0 - np.min(soc),
        "avg_p_gen": np.mean(p_gen),
        "total_payload_wh": np.sum(p_payload_actual) * dt_hr,
        "brownout_min": brownout_steps * dt_s / 60.0,
        "min_temp_c": np.min(temp_k - 273.15),
        "max_temp_c": np.max(temp_k - 273.15),
        "heater_duty_pct": 100.0 * np.mean(heater_on_hist),
    }


if __name__ == "__main__":
    from orbit_module import propagate_orbit
    t, r, _, ecl = propagate_orbit(2 * ORBIT_PERIOD, dt_s=10.0)
    rb = run_mission_simulation(t, r, ecl, mode="baseline")
    ri = run_mission_simulation(t, r, ecl, mode="innovative")
    print(f"[Eco-Slew Test - 2 Orbits] Baseline Min SoC: {rb['min_soc']:.1f}% | "
          f"Eco-Slew Min SoC: {ri['min_soc']:.1f}%")
