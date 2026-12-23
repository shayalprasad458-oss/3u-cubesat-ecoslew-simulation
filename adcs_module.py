"""
adcs_module.py
Subpart 2: 3U CubeSat Attitude Determination & Control System (ADCS)
using Quaternion Kinematics, Tilted Magnetic Dipole, and B-Dot Law.
"""
import numpy as np
from config import R_EARTH, OMEGA_EARTH, B0_DIPOLE, ORBIT_PERIOD, I_BODY, M_MAX_MTQ
from orbit_module import propagate_orbit


def quat_to_dcm(q):
    """Converts scalar-first quaternion [q0, q1, q2, q3] to ECI->Body DCM."""
    q0, q1, q2, q3 = q
    return np.array([
        [1 - 2*(q2**2 + q3**2), 2*(q1*q2 + q0*q3),     2*(q1*q3 - q0*q2)],
        [2*(q1*q2 - q0*q3),     1 - 2*(q1**2 + q3**2), 2*(q2*q3 + q0*q1)],
        [2*(q1*q3 + q0*q2),     2*(q2*q3 - q0*q1),     1 - 2*(q1**2 + q2**2)]
    ])


def geomagnetic_field_eci(r_vec_km, t_s):
    """Tilted rotating Earth magnetic dipole field in ECI frame (Tesla)."""
    r_norm = np.linalg.norm(r_vec_km)
    r_hat = r_vec_km / r_norm

    tilt = np.radians(11.5)
    lon = OMEGA_EARTH * t_s
    m_hat = np.array([
        np.sin(tilt) * np.cos(lon),
        np.sin(tilt) * np.sin(lon),
        np.cos(tilt)
    ])

    scale = B0_DIPOLE * (R_EARTH / r_norm) ** 3
    return scale * (3.0 * np.dot(m_hat, r_hat) * r_hat - m_hat)


def run_bdot_detumbling(sim_duration_s=ORBIT_PERIOD, dt_s=2.0):
    """Simulates 1-orbit B-Dot magnetic detumbling from ~15 deg/s initial tumble."""
    t_arr, r_arr, _, _ = propagate_orbit(sim_duration_s, dt_s)
    n = len(t_arr)

    omega_hist = np.zeros((n, 3))
    dipole_hist = np.zeros((n, 3))

    # Initial post-deployment tumble (~15.1 deg/s total)
    q = np.array([1.0, 0.0, 0.0, 0.0])
    w = np.array([0.15, -0.12, 0.18])  # rad/s
    k_bdot = 1.6e5                     # Tuned B-Dot controller gain

    def adcs_deriv(att_state, b_eci):
        q_cur = att_state[:4]
        w_cur = att_state[4:]

        dcm = quat_to_dcm(q_cur)
        b_body = dcm @ b_eci

        # B-Dot control law: m = -k * dB/dt ~ k * (omega x B_body)
        b_dot_approx = -np.cross(w_cur, b_body)
        m_cmd = np.clip(-k_bdot * b_dot_approx, -M_MAX_MTQ, M_MAX_MTQ)
        tau_mag = np.cross(m_cmd, b_body)

        # Environmental disturbance torque (~1e-7 Nm)
        tau_dist = np.array([1.2e-7, -0.8e-7, 0.5e-7])

        # Quaternion kinematics
        wx, wy, wz = w_cur
        omega_mat = np.array([
            [0.0, -wx, -wy, -wz],
            [wx,  0.0,  wz, -wy],
            [wy,  -wz, 0.0,  wx],
            [wz,   wy, -wx, 0.0]
        ])
        q_dot = 0.5 * (omega_mat @ q_cur)

        # Euler rigid-body dynamics
        h_vec = I_BODY * w_cur
        w_dot = (tau_mag + tau_dist - np.cross(w_cur, h_vec)) / I_BODY
        return np.concatenate((q_dot, w_dot)), m_cmd

    att_state = np.concatenate((q, w))
    for i in range(n):
        b_eci = geomagnetic_field_eci(r_arr[i], t_arr[i])
        _, m_cmd = adcs_deriv(att_state, b_eci)
        omega_hist[i] = att_state[4:]
        dipole_hist[i] = m_cmd

        if i < n - 1:
            k1, _ = adcs_deriv(att_state, b_eci)
            k2, _ = adcs_deriv(att_state + 0.5 * dt_s * k1, b_eci)
            k3, _ = adcs_deriv(att_state + 0.5 * dt_s * k2, b_eci)
            k4, _ = adcs_deriv(att_state + dt_s * k3, b_eci)
            att_state = att_state + (dt_s / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
            att_state[:4] /= np.linalg.norm(att_state[:4])

    return t_arr, omega_hist, dipole_hist


if __name__ == "__main__":
    t_a, w_h, _ = run_bdot_detumbling()
    w0 = np.linalg.norm(np.degrees(w_h[0]))
    wf = np.linalg.norm(np.degrees(w_h[-1]))
    print(f"[ADCS Module Test] Initial Rate: {w0:.2f} deg/s -> Final Rate: {wf:.2f} deg/s")
