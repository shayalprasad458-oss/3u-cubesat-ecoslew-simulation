# 3U CubeSat Adaptive "Eco-Slew" Digital Twin (Python Simulation)

**Project Title:** Design and Python Simulation of an Adaptive Eclipse-Aware Attitude, Power, and Thermal Control System ("Eco-Slew") for a 3U CubeSat in Low Earth Orbit

A modular, pure-Python (`numpy` + `matplotlib`) spacecraft digital twin modeling a 3U CubeSat (10 x 10 x 30 cm, 4 kg) in a 550 km Sun-Synchronous Orbit (97.6 deg inclination).

---

## Innovation: Adaptive "Eco-Slew" Controller
Conventional static nadir-pointing CubeSats harvest minimal solar power during low-elevation twilight arcs and suffer battery brownouts under heavy imaging loads. This simulation benchmarks a **Baseline Static Nadir** controller against an autonomous **Adaptive Eco-Slew Mode Manager** that:
1. Slews the deployable solar arrays toward the Sun during non-imaging sunlit twilight arcs.
2. Uses a 10-minute predictive eclipse look-ahead and State-of-Charge (SoC) thresholds to smoothly throttle payload load before Earth shadow entry.
3. Couples electrical power dissipation directly with a lumped-node thermal model and an autonomous hysteresis survival heater (+2 C ON / +5 C OFF).

---

## Verified Simulation Results (8 Orbits, 550 km SSO)

* **Orbital Period:** 95.65 min | **Eclipse Fraction:** 35.9% (34.3 min/orbit)
* **ADCS B-Dot Detumbling (1 Orbit):** 15.08 deg/s -> 0.14 deg/s

| Metric | Baseline (Static Nadir) | Innovative (Eco-Slew) |
| :--- | :---: | :---: |
| **Average Solar Harvest (W)** | 6.74 | **10.15 (+50.6%)** |
| **Minimum Battery SoC (%)** | 1.7 | **65.5** |
| **Maximum Depth of Discharge (%)** | 98.3 | **34.5** |
| **Total Brownout Time (min)** | 406.5 | **0.0** |
| **Delivered Payload Energy (Wh)** | 24.50 | **36.61 (+49.4%)** |
| **Bulk Temperature Range (C)** | -13.1 to 13.8 | **-8.9 to 13.8** |

---

## Repository Structure

```text
├── config.py                            # Shared physical constants & 3U CubeSat specs
├── orbit_module.py                      # J2-perturbed LEO RK4 propagator & cylindrical eclipse model
├── adcs_module.py                       # Quaternion kinematics, tilted dipole & B-Dot detumbling
├── eps_module.py                        # Solar incidence generation & 40 Wh Li-ion battery model
├── thermal_module.py                    # Lumped-node Al-6061 thermal balance & survival heater
├── ecoslew_manager.py                   # Adaptive Eco-Slew mode manager & coupled mission loop
├── main.py                              # Master runner, benchmark table & plot generator
├── requirements.txt                     # Python dependencies (numpy, matplotlib)
├── fig1_orbit_eclipse_3d.png            # 3D 550 km SSO trajectory & eclipse arc
├── fig2_adcs_bdot_detumbling.png        # 1-orbit B-Dot angular rate decay & dipole moments
├── fig3_eps_baseline_vs_innovative.png  # 8-orbit Baseline vs. Eco-Slew SoC & power harvest
└── fig4_thermal_profile.png             # Coupled thermal cycling & survival heater activity
```

---

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the complete simulation:**
   ```bash
   python main.py
   ```
3. **Test any individual subsystem:**
   ```bash
   python orbit_module.py
   python adcs_module.py
   python eps_module.py
   python thermal_module.py
   python ecoslew_manager.py
   ```

---

## Output Plots

![3D Orbit and Eclipse](fig1_orbit_eclipse_3d.png)
![ADCS B-Dot Detumbling](fig2_adcs_bdot_detumbling.png)
![EPS Baseline vs Eco-Slew](fig3_eps_baseline_vs_innovative.png)
![Thermal Profile](fig4_thermal_profile.png)
