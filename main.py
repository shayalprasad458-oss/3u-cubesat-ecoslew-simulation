"""
main.py
Master Runner: Executes all 5 CubeSat modules, benchmarks Baseline vs. Eco-Slew,
prints the VTU comparison table, and saves 4 high-DPI PNG figures.
"""
import numpy as np
import matplotlib.pyplot as plt

from config import R_EARTH, ORBIT_PERIOD, SUN_VEC_ECI, SOC_BROWNOUT
from orbit_module import propagate_orbit
from adcs_module import run_bdot_detumbling
from ecoslew_manager import run_mission_simulation


def generate_all_plots(t_orb, r_orb, ecl_orb, t_adcs, w_hist, m_hist, res_base, res_inno):
    """Generates and saves 4 publication-ready PNG figures."""
    # --- FIGURE 1: 3D LEO Orbit & Eclipse ---
    fig1 = plt.figure(figsize=(8, 7), dpi=200)
    ax1 = fig1.add_subplot(111, projection="3d")
    u, v = np.mgrid[0:2*np.pi:30j, 0:np.pi:20j]
    ax1.plot_surface(
        R_EARTH * np.cos(u) * np.sin(v),
        R_EARTH * np.sin(u) * np.sin(v),
        R_EARTH * np.cos(v),
        color="#2b6cb0", alpha=0.35, edgecolor="none"
    )
    one_orb_idx = int(ORBIT_PERIOD / (t_orb[1] - t_orb[0]))
    r1, e1 = r_orb[:one_orb_idx], ecl_orb[:one_orb_idx]
    ax1.scatter(r1[~e1, 0], r1[~e1, 1], r1[~e1, 2], c="#f59e0b", s=8, label="Sunlit Arc")
    ax1.scatter(r1[e1, 0], r1[e1, 1], r1[e1, 2], c="#1e293b", s=10, label="Earth Eclipse Arc")
    s_arrow = SUN_VEC_ECI * 9500.0
    ax1.quiver(0, 0, 0, s_arrow[0], s_arrow[1], s_arrow[2],
               color="#ea580c", linewidth=2.2, label="Sun Direction")
    ax1.set_title("550 km Sun-Synchronous LEO Orbit & Eclipse Geometry", fontsize=12, fontweight="bold")
    ax1.set_xlabel("ECI X (km)")
    ax1.set_ylabel("ECI Y (km)")
    ax1.set_zlabel("ECI Z (km)")
    ax1.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig("fig1_orbit_eclipse_3d.png", dpi=200)
    plt.close(fig1)

    # --- FIGURE 2: ADCS B-Dot Detumbling ---
    t_min_adcs = t_adcs / 60.0
    w_deg = np.degrees(w_hist)
    w_mag = np.linalg.norm(w_deg, axis=1)
    fig2, (ax2a, ax2b) = plt.subplots(2, 1, figsize=(9, 6.5), dpi=200, sharex=True)
    ax2a.plot(t_min_adcs, w_deg[:, 0], label=r"$\omega_x$", alpha=0.8)
    ax2a.plot(t_min_adcs, w_deg[:, 1], label=r"$\omega_y$", alpha=0.8)
    ax2a.plot(t_min_adcs, w_deg[:, 2], label=r"$\omega_z$", alpha=0.8)
    ax2a.plot(t_min_adcs, w_mag, "k--", linewidth=2.0, label=r"$|\omega|$ Total Rate")
    ax2a.axhline(0.5, color="green", linestyle=":", label="Detumble Target (0.5 deg/s)")
    ax2a.set_ylabel("Angular Velocity (deg/s)")
    ax2a.set_title("3U CubeSat B-Dot Magnetic Detumbling Performance (1 Orbit)", fontsize=12, fontweight="bold")
    ax2a.grid(True, linestyle="--", alpha=0.5)
    ax2a.legend(ncol=3, fontsize=8.5)

    ax2b.plot(t_min_adcs, m_hist[:, 0], label=r"$m_x$")
    ax2b.plot(t_min_adcs, m_hist[:, 1], label=r"$m_y$")
    ax2b.plot(t_min_adcs, m_hist[:, 2], label=r"$m_z$")
    ax2b.set_xlabel("Time Since Deployment (minutes)")
    ax2b.set_ylabel(r"Magnetorquer Dipole ($\mathrm{A\cdot m^2}$)")
    ax2b.set_title("Commanded 3-Axis Magnetorquer Dipole Moments (Sat. = ±0.2 A·m²)", fontsize=11)
    ax2b.grid(True, linestyle="--", alpha=0.5)
    ax2b.legend(ncol=3, fontsize=8.5)
    plt.tight_layout()
    plt.savefig("fig2_adcs_bdot_detumbling.png", dpi=200)
    plt.close(fig2)

    # --- FIGURE 3: Baseline vs. Adaptive Eco-Slew EPS ---
    t_hr = t_orb / 3600.0
    fig3, (ax3a, ax3b) = plt.subplots(2, 1, figsize=(10, 7.2), dpi=200, sharex=True)
    for ax in (ax3a, ax3b):
        ax.fill_between(t_hr, 0, 108, where=ecl_orb, color="gray", alpha=0.15,
                        label="Eclipse" if ax == ax3a else None)
    ax3a.plot(t_hr, res_base["soc"], color="#dc2626", linewidth=2.0, linestyle="--",
              label="Baseline (Static Nadir)")
    ax3a.plot(t_hr, res_inno["soc"], color="#059669", linewidth=2.3,
              label="Innovative (Eco-Slew Adaptive)")
    ax3a.axhline(70.0, color="#0284c7", linestyle=":", linewidth=1.3, label="Healthy DoD Limit (70% SoC)")
    ax3a.axhline(SOC_BROWNOUT, color="#991b1b", linestyle="-.", linewidth=1.3, label="Brownout Threshold (20% SoC)")
    ax3a.set_ylim(0, 108)
    ax3a.set_ylabel("Battery State of Charge (%)")
    ax3a.set_title("EPS Performance Over 8 Orbits: Baseline vs. Adaptive Eco-Slew", fontsize=12, fontweight="bold")
    ax3a.grid(True, linestyle="--", alpha=0.5)
    ax3a.legend(loc="upper right", ncol=3, fontsize=8.2)

    ax3b.plot(t_hr, res_base["p_gen"], color="#dc2626", alpha=0.65, linestyle="--", label="Baseline Solar Gen (W)")
    ax3b.plot(t_hr, res_inno["p_gen"], color="#059669", alpha=0.85, label="Eco-Slew Solar Gen (W)")
    ax3b.plot(t_hr, res_inno["p_load"], color="#2563eb", alpha=0.75, linewidth=1.2, label="Eco-Slew Total Load (W)")
    ax3b.set_ylim(0, 22)
    ax3b.set_xlabel("Mission Elapsed Time (hours)")
    ax3b.set_ylabel("Power (Watts)")
    ax3b.set_title("Instantaneous Solar Power Harvest & Dynamic Load Profile", fontsize=11)
    ax3b.grid(True, linestyle="--", alpha=0.5)
    ax3b.legend(loc="upper right", ncol=3, fontsize=8.5)
    plt.tight_layout()
    plt.savefig("fig3_eps_baseline_vs_innovative.png", dpi=200)
    plt.close(fig3)

    # --- FIGURE 4: Coupled Thermal Profile ---
    fig4, ax4 = plt.subplots(figsize=(9.5, 4.8), dpi=200)
    ax4.fill_between(t_hr, -15, 25, where=ecl_orb, color="gray", alpha=0.18, label="Earth Eclipse")
    ax4.plot(t_hr, res_inno["temp_c"], color="#ea580c", linewidth=2.0, label="3U CubeSat Bulk Temp (°C)")
    ax4.axhline(0.0, color="#2563eb", linestyle="--", linewidth=1.2, label="Li-Ion Min Charge Limit (0 °C)")
    ax4.axhline(2.0, color="#0891b2", linestyle=":", linewidth=1.2, label="Survival Heater Trigger (+2 °C)")
    h_idx = res_inno["heater_on"]
    if np.any(h_idx):
        ax4.scatter(t_hr[h_idx], res_inno["temp_c"][h_idx], color="#7c3aed", s=10, zorder=5,
                    label="Survival Heater ON (2.5 W)")
    ax4.set_ylim(-12, 22)
    ax4.set_xlabel("Mission Elapsed Time (hours)")
    ax4.set_ylabel("Temperature (°C)")
    ax4.set_title("Coupled Lumped-Node Thermal Cycling & Autonomous Survival Heater", fontsize=12, fontweight="bold")
    ax4.grid(True, linestyle="--", alpha=0.5)
    ax4.legend(loc="upper right", ncol=2, fontsize=8.5)
    plt.tight_layout()
    plt.savefig("fig4_thermal_profile.png", dpi=200)
    plt.close(fig4)


def main():
    print("Running Modular 3U CubeSat Digital Twin Simulation...")
    t_adcs, w_hist, m_hist = run_bdot_detumbling(sim_duration_s=ORBIT_PERIOD, dt_s=2.0)
    init_rate = np.linalg.norm(np.degrees(w_hist[0]))
    final_rate = np.linalg.norm(np.degrees(w_hist[-1]))

    t_orb, r_orb, _, ecl_orb = propagate_orbit(total_time_s=8 * ORBIT_PERIOD, dt_s=10.0)
    eclipse_pct = 100.0 * np.mean(ecl_orb)

    res_base = run_mission_simulation(t_orb, r_orb, ecl_orb, mode="baseline")
    res_inno = run_mission_simulation(t_orb, r_orb, ecl_orb, mode="innovative")

    generate_all_plots(t_orb, r_orb, ecl_orb, t_adcs, w_hist, m_hist, res_base, res_inno)

    solar_gain_pct = 100.0 * (res_inno["avg_p_gen"] - res_base["avg_p_gen"]) / res_base["avg_p_gen"]
    print("\n" + "=" * 74)
    print("  3U CUBESAT SIMULATION RESULTS SUMMARY (8 ORBITS, 550 km SSO)")
    print("=" * 74)
    print(f"  Orbital Period            : {ORBIT_PERIOD/60.0:.2f} min")
    print(f"  Eclipse Fraction          : {eclipse_pct:.1f}% ({eclipse_pct/100*ORBIT_PERIOD/60:.1f} min/orbit)")
    print(f"  B-Dot Detumbling (1 Orb)  : {init_rate:.2f} deg/s  -->  {final_rate:.2f} deg/s")
    print("-" * 74)
    print(f"  {'Metric':<32} | {'Baseline (Nadir)':<17} | {'Innovative (Eco-Slew)':<20}")
    print("-" * 74)
    print(f"  {'Avg Solar Harvest (W)':<32} | {res_base['avg_p_gen']:<17.2f} | {res_inno['avg_p_gen']:<20.2f}")
    print(f"  {'Minimum Battery SoC (%)':<32} | {res_base['min_soc']:<17.1f} | {res_inno['min_soc']:<20.1f}")
    print(f"  {'Maximum Depth of Discharge (%)':<32} | {res_base['max_dod']:<17.1f} | {res_inno['max_dod']:<20.1f}")
    print(f"  {'Total Brownout Time (min)':<32} | {res_base['brownout_min']:<17.1f} | {res_inno['brownout_min']:<20.1f}")
    print(f"  {'Delivered Payload Energy (Wh)':<32} | {res_base['total_payload_wh']:<17.2f} | {res_inno['total_payload_wh']:<20.2f}")
    print(f"  {'Temp Range (min / max °C)':<32} | {res_base['min_temp_c']:>5.1f} / {res_base['max_temp_c']:<9.1f} | {res_inno['min_temp_c']:>5.1f} / {res_inno['max_temp_c']:<12.1f}")
    print("=" * 74)
    print(f"  INNOVATION GAIN: +{solar_gain_pct:.1f}% higher orbit-average solar power harvest!")
    print("=" * 74)


if __name__ == "__main__":
    main()
