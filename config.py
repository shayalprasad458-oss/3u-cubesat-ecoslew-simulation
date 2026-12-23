"""
config.py
Shared physical constants, 550 km Sun-Synchronous Orbit parameters,
and 3U CubeSat subsystem specifications.
"""
import numpy as np

# Physical & Orbital Constants
MU_EARTH = 398600.4418        # km^3/s^2
R_EARTH = 6378.137            # km
J2_EARTH = 1.08262668e-3      # Earth oblateness coefficient
OMEGA_EARTH = 7.2921159e-5    # rad/s (Earth rotation rate)
B0_DIPOLE = 3.12e-5           # Tesla (equatorial surface magnetic field)
SIGMA_SB = 5.670374419e-8     # W/(m^2*K^4) Stefan-Boltzmann constant
SOLAR_FLUX = 1361.0           # W/m^2 (AM0 solar constant)

# 550 km Sun-Synchronous Orbit (SSO)
ALT_KM = 550.0
A_ORBIT = R_EARTH + ALT_KM
INC_RAD = np.radians(97.6)
V_CIRC = np.sqrt(MU_EARTH / A_ORBIT)
ORBIT_PERIOD = 2.0 * np.pi * np.sqrt(A_ORBIT**3 / MU_EARTH)  # ~5739 s

# Sun direction in ECI (~25 deg beta angle -> ~35.9% eclipse per orbit)
SUN_VEC_ECI = np.array([np.cos(np.radians(25.0)), np.sin(np.radians(25.0)), 0.0])
SUN_VEC_ECI /= np.linalg.norm(SUN_VEC_ECI)

# 3U CubeSat Mechanical & Inertia Properties (0.1 x 0.1 x 0.3 m, 4.0 kg)
MASS_KG = 4.0
I_BODY = np.array([0.0333, 0.0333, 0.0067])  # Principal MOI (kg*m^2)
M_MAX_MTQ = 0.20                             # Max magnetorquer dipole (A*m^2)

# Electrical Power System (EPS) Parameters
E_BAT_MAX_WH = 40.0           # 40 Wh Li-ion battery pack
SOC_INIT = 75.0               # Initial State of Charge (%)
SOC_BROWNOUT = 20.0           # Critical low-voltage shutdown threshold (%)
P_MAIN_SOLAR = 18.0           # Peak power of deployable +Z solar array (W)
P_SIDE_SOLAR = 3.0            # Peak power of body-mounted side panels (W)
P_BUS_W = 3.6                 # OBC + EPS + Comms baseline load (W)
P_ADCS_NADIR_W = 1.1          # Standard nadir attitude hold power (W)
P_ADCS_SLEW_W = 1.45          # Active sun-tracking slew power (W)
P_PAYLOAD_W = 10.5            # Optical imager + data handling payload (W)
P_HEATER_W = 2.5              # Autonomous survival heater power (W)
ETA_CHARGE = 0.90             # Battery charge/MPPT efficiency
ETA_DISCHARGE = 0.92          # Battery discharge efficiency

# Thermal Control System (TCS) Parameters (Lumped-Node Al-6061 3U Structure)
CP_SC = 900.0                 # Specific heat capacity J/(kg*K)
ALPHA_SOLAR = 0.55            # Average solar absorptivity
EPS_IR = 0.78                 # Average IR emissivity
A_RAD_M2 = 0.14               # Total radiating surface area (m^2)
A_PROJ_M2 = 0.036             # Effective sun/Earth projected area (m^2)
T_HEATER_ON_K = 275.15        # Heater turns ON below +2 C
T_HEATER_OFF_K = 278.15       # Heater turns OFF above +5 C
