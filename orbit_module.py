"""
orbit_module.py
Subpart 1: J2-Perturbed LEO Orbit Propagator (RK4) and Cylindrical Eclipse Detector.
"""
import numpy as np
from config import (
    MU_EARTH, R_EARTH, J2_EARTH, A_ORBIT, V_CIRC, INC_RAD,
    ORBIT_PERIOD, SUN_VEC_ECI
)


def orbit_derivatives(state):
    """Computes [vx, vy, vz, ax, ay, az] including Earth J2 perturbation."""
    r_vec = state[:3]
    v_vec = state[3:]
    r = np.linalg.norm(r_vec)

    # Two-body gravity
    a_2b = -MU_EARTH * r_vec / (r**3)

    # J2 zonal harmonic perturbation (Earth oblateness)
    z_ratio_sq = (r_vec[2] / r) ** 2
    k_j2 = 1.5 * J2_EARTH * MU_EARTH * (R_EARTH**2) / (r**5)
    a_j2 = np.array([
        k_j2 * r_vec[0] * (5.0 * z_ratio_sq - 1.0),
        k_j2 * r_vec[1] * (5.0 * z_ratio_sq - 1.0),
        k_j2 * r_vec[2] * (5.0 * z_ratio_sq - 3.0),
    ])
    return np.concatenate((v_vec, a_2b + a_j2))


def rk4_step(func, state, dt):
    """4th-order Runge-Kutta numerical integration step."""
    k1 = func(state)
    k2 = func(state + 0.5 * dt * k1)
    k3 = func(state + 0.5 * dt * k2)
    k4 = func(state + dt * k3)
    return state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def check_eclipse(r_vec_km, sun_unit=SUN_VEC_ECI):
    """Cylindrical Earth-shadow model. Returns True if spacecraft is in eclipse."""
    proj = np.dot(r_vec_km, sun_unit)
    if proj < 0.0:
        perp_dist = np.linalg.norm(r_vec_km - proj * sun_unit)
        return perp_dist < R_EARTH
    return False


def propagate_orbit(total_time_s, dt_s=10.0):
    """Propagates 550 km SSO orbit and returns time, position, velocity, eclipse."""
    steps = int(total_time_s / dt_s) + 1
    t_arr = np.linspace(0.0, total_time_s, steps)
    r_arr = np.zeros((steps, 3))
    v_arr = np.zeros((steps, 3))
    ecl_arr = np.zeros(steps, dtype=bool)

    state = np.array([
        A_ORBIT, 0.0, 0.0,
        0.0, V_CIRC * np.cos(INC_RAD), V_CIRC * np.sin(INC_RAD)
    ])

    for i in range(steps):
        r_arr[i] = state[:3]
        v_arr[i] = state[3:]
        ecl_arr[i] = check_eclipse(state[:3], SUN_VEC_ECI)
        if i < steps - 1:
            state = rk4_step(orbit_derivatives, state, dt_s)

    return t_arr, r_arr, v_arr, ecl_arr


if __name__ == "__main__":
    t, r, v, ecl = propagate_orbit(ORBIT_PERIOD, dt_s=10.0)
    print(f"[Orbit Module Test] Period: {ORBIT_PERIOD/60:.2f} min | "
          f"Eclipse: {100.0 * np.mean(ecl):.1f}% of orbit")
