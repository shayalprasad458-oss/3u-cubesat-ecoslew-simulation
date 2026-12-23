"""
thermal_module.py
Subpart 4: Lumped-Node Spacecraft Thermal Control System (TCS)
Models solar, albedo, Earth IR, internal dissipation, deep-space radiation,
and an autonomous hysteresis survival heater (+2 C ON / +5 C OFF).
"""
from config import (
    MASS_KG, CP_SC, ALPHA_SOLAR, EPS_IR, A_RAD_M2, A_PROJ_M2,
    SOLAR_FLUX, SIGMA_SB, P_HEATER_W, T_HEATER_ON_K, T_HEATER_OFF_K
)


def update_heater_state(t_sc_k, heater_active):
    """Hysteresis thermostat for Li-ion battery survival heater."""
    if t_sc_k < T_HEATER_ON_K:
        heater_active = True
    elif t_sc_k > T_HEATER_OFF_K:
        heater_active = False

    p_heater_w = P_HEATER_W if heater_active else 0.0
    return heater_active, p_heater_w


def update_temperature(t_sc_k, cos_subsolar, in_eclipse, p_elec_w, p_heater_w, dt_s):
    """Advances lumped-node spacecraft temperature by one time step (Kelvin)."""
    q_solar = 0.0 if in_eclipse else ALPHA_SOLAR * SOLAR_FLUX * A_PROJ_M2
    q_albedo = 0.0 if (in_eclipse or cos_subsolar <= 0.0) else 0.25 * 0.30 * q_solar * cos_subsolar
    q_earth_ir = EPS_IR * 237.0 * A_PROJ_M2
    q_internal = 0.85 * p_elec_w + p_heater_w
    q_rad = EPS_IR * SIGMA_SB * A_RAD_M2 * (t_sc_k**4)

    dT_dt = (q_solar + q_albedo + q_earth_ir + q_internal - q_rad) / (MASS_KG * CP_SC)
    return t_sc_k + dT_dt * dt_s


if __name__ == "__main__":
    t_test = 274.0  # +0.85 C
    h_on, p_h = update_heater_state(t_test, False)
    t_next = update_temperature(t_test, cos_subsolar=-0.5, in_eclipse=True,
                                p_elec_w=4.4, p_heater_w=p_h, dt_s=60.0)
    print(f"[Thermal Module Test] Heater ON: {h_on} ({p_h} W) | "
          f"Temp: {t_test-273.15:.2f} C -> {t_next-273.15:.2f} C")
