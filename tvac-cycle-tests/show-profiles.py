import matplotlib.pyplot as plt
import matplotlib

params_template = {
    'TO_min': 0,  # °C
    'TO_max': 40,  # °C
    'TNO_min': -30,  # °C
    'TNO_max': 60,  # °C
    'TSO_min': -20,  # °C
    'T_nom': 22,  # °C
    'P_nom': 1e3,  # mbar
    'P_min': 1e-5,  # mbar
    'n': 8,
    'T_change': 20,  # K/min
    'P_change': 1,  # minutes / 10x
    'functional_dwell_time': 15,  # min
    'perf_dwell_time': 120,  # min
    'switch_off_time': 15,  # min
}

# OBMCU - QM
params_obmcu_qt = params_template | {
    'TO_min': 0,  # °C
    'TO_max': 40,  # °C
    'TNO_min': -30,  # °C
    'TNO_max': 60,  # °C
    'TSO_min': -20,  # °C
    'n': 8,
}

# OBMCU - AT
params_obmcu_at =  params_template | {
    'TO_min': 5,  # °C
    'TO_max': 35,  # °C
    'TNO_min': -25,  # °C
    'TNO_max': 55,  # °C
    'TSO_min': -15,  # °C
    'n': 4,
}

# FSUA - QM
params_fsua_qt = params_template | {
    'TO_min': 5,  # °C
    'TO_max': 40,  # °C
    'TNO_min': -10,  # °C
    'TNO_max': 50,  # °C
    'TSO_min': -10,  # °C
    'n': 8,
}

# FSUA - AT
params_fsua_at = params_template | {
    'TO_min': 10,  # °C
    'TO_max': 35,  # °C
    'TNO_min': -5,  # °C
    'TNO_max': 45,  # °C
    'TSO_min': -5,  # °C
    'n': 4,
}

from util import *

# OBMCU qualification
plt.figure()
profile = build_profile(params_obmcu_qt)
process_profile(params_obmcu_qt, profile)
plt.title("TVac cycling - OBMCU - qualification test")

# OBMCU acceptance
plt.figure()
profile = build_profile_redundancy(params_obmcu_at)
process_profile(params_obmcu_at, profile)
plt.title("TVac cycling - OBMCU - acceptance test")

# FSUA qualification
plt.figure()
plt.subplot(211)
profile = build_profile_redundancy(params_fsua_at)
process_profile(params_fsua_at, profile)
plt.title("TVac cycling - FSUA - qualification tests of Q1, Q2")

plt.subplot(212)
profile = build_profile_redundancy(params_fsua_qt)
process_profile(params_fsua_qt, profile)
plt.title("TVac cycling - FSUA - qualification tests of Q3")

# FSUA acceptance
plt.figure()
profile = build_profile_redundancy(params_fsua_at)
process_profile(params_fsua_at, profile)
plt.title("TVac cycling - FSUA - acceptance tests")


plt.show()
