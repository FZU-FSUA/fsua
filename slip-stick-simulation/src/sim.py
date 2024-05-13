from scipy.integrate import ode
import matplotlib.pyplot as plt
from scipy import interpolate
import numpy as np

consts = {
    # geometry definition
    'F_preload': 20,  # N
    # 'F_preload': 4,  # N
    'r_F': 7.85e-3,  # m
    'r_P': 11.1e-3,  # m
    'N_P': 2,  # how many piezos are operational
    'J_rot': 1.6e-06,  # kg*m^2, rotor inertia
    'J_stat': 8.66e-8,

    # friction definition
    'f_brk': 0.2,  # 1,  static friction coef.
    'f_c': 0.1,  # 1, minimum dynamic friction coefficient
    'f': 0,  # viscous friction coefficient
    # 'v_brk': 1e0,  # Stribeck velocity, i.e. a velocity at which the frictional force reaches its minimum
    'v_brk': 1e-4,  # Stribeck velocity, i.e. a velocity at which the frictional force reaches its minimum

    # piezo definition
    'F_block': 168,  # N, blocking force
    'dL_fs': 2.55e-6,  # m, free stroke
    'V_fs': 60,  # V, at what voltage is the free stroke
    'F_piezo_preload': 30,  # N, preload applied to the piezo, each piezo is presses by this force
    'k_mech': 2.9e5,  # N/m, mechanism stiffness
    'damping': 1e2,  # N/(m/s)

    # pulse profile
    'V_x': [0e-6, 10.0e-6, 20.0e-6, 100.0e-6],
    'V_y': [0, 0, 60, 0],
    'freq': 200,

    # timing
    't_start': 0e-6,  # s
    't_end': 1e-2,  # s
    't_step': 1.0e-8,  # s
}

v_interp = interpolate.interp1d(consts['V_x'], consts['V_y'], kind='linear', bounds_error=False, fill_value=0.0)


def voltage(t):
    return v_interp(np.mod(t, (1.0 / consts['freq'])))


def get_v(omega_stat: float, omega_rot: float) -> float:
    # gets actual velocity difference used in friction calculation
    return consts['r_F'] * (omega_stat - omega_rot)

def F_F(v: float) -> float:
    # friction force calculation, based on https://space-cas-cz.atlassian.net/wiki/spaces/LISA/pages/369000449/SlipStick+simulation#2023-11-28---Simulation-in-Matlab-Simulink
    vst = consts['v_brk'] * np.sqrt(2)
    vcoul = consts['v_brk'] / 10.0
    output = consts['F_preload'] * (
            np.sqrt(2.0 * np.e) * (consts['f_brk'] - consts['f_c']) * np.exp(-(v / vst) ** 2) * v / vst
            + consts['f_c'] * np.tanh(v / vcoul)
    ) + consts['f'] * v
    return output

def F_mech(phi_stat:float, omega_stat:float)->float:
    # reaction force of the mechanism
    return - consts['k_mech'] * consts['r_P'] * phi_stat * consts['N_P'] - consts['damping']*consts['r_P']*omega_stat * consts['N_P']

class preloaded_piezo:
    def __init__(self, F_block, dL_fs, F_piezo_preload, V_fs):
        # piezo stiffness
        kp = F_block / dL_fs

        # How much the piezo is compresses by the preload force. This is a negative number, when there is no preload force it is 0.
        # When preload force is applied the piezo is compressed and therefore now its size is smaller then the nominal, i.e. the negative number
        self.L_pre = -F_piezo_preload / kp

        # Max achievable force with preloaded piezo
        F_max = F_block - F_piezo_preload

        # The effective stiffness of the preloaded piezo
        self.kp_pre = F_max/dL_fs

        # Electrical stiffness
        self.kv = V_fs/dL_fs

    def F_p(self, voltage: float, displacement: float) -> float:
        # because the displacement used in the force calculation goes from self.L_pre (negative number) to dL_fs + self.L_pre
        displacement = displacement + self.L_pre

        L_static = self.L_pre + voltage/self.kv
        F_eff = (L_static-displacement)*self.kp_pre
        return F_eff


piezo_obj = preloaded_piezo(consts['F_block'], consts['dL_fs'], consts['F_piezo_preload'], consts['V_fs'])

def F_tot(t:float, phi_stat:float, omega_stat:float)->float:
    # total force given by piezos and mechanism, return N
    #return consts['N_P'] * F_p(voltage(t)) + F_mech(phi_stat, omega_stat)
    return consts['N_P'] * piezo_obj.F_p(voltage(t), consts['r_P'] * phi_stat) + F_mech(phi_stat, omega_stat)
    
def F_p_old(voltage: float) -> float:
    # single piezo force at given voltage, return N
    kp = consts['F_block'] / consts['dL_fs']
    output = (consts['F_block'] - consts['F_piezo_preload']) * (1 - kp / (kp + consts['k_mech'])) * voltage / consts[
        'V_fs']
    return output


def dF(t:float, y:np.ndarray):
    phi_rot, omega_rot, phi_stat, omega_stat = y
    v = get_v(omega_stat, omega_rot)
    dydt = [
        omega_rot,
        F_F(v) * consts['r_F'] / consts['J_rot'],
        omega_stat,
        (
                F_tot(t, phi_stat, omega_stat)*consts['r_P']
                - F_F(v) * consts['r_F']
        ) / consts['J_stat']
    ]
    return dydt


t = np.linspace(consts['t_start'], consts['t_end'], int((consts['t_end'] - consts['t_start']) / consts['t_step']))
phi_rot_ini = 0.0
omega_rot_ini = 0.0
phi_stat_ini = 0.0
omega_stat_ini = 0.0
t_start=consts['t_start']
y_start = [phi_rot_ini, omega_rot_ini, phi_stat_ini, omega_stat_ini]

r = ode(dF).set_integrator('zvode', method='bdf')
r.set_initial_value(y_start, t_start)
sol=[]
t=[]
old_ratio=-1
while r.successful() and r.t < consts['t_end']:
    row=r.integrate(r.t+consts['t_step'])
    tp=r.t+consts['t_step']
    sol.append(row)
    t.append(tp)
    ratio=int(tp/consts['t_end']*100)
    if old_ratio!=ratio:
        print(ratio)
        old_ratio=ratio
sol=np.array(sol)
t=np.array(t)

# sol = odeint(dF, y_start, t)
omega_stat = np.real(sol[:, 3])
omega_rot = np.real(sol[:, 1])
phi_stat = np.real(sol[:, 2])
phi_rot = np.real(sol[:, 0])

fig1, axs1 =plt.subplots(2, 3, figsize=(20, 10))

axs1[0,0].plot(t, omega_rot, 'r-', label='omega_rot')
axs1[0,0].plot(t, omega_stat, 'g-', label='omega_stat')
axs1[0,0].legend(loc='best')
axs1[0,0].set_xlabel('t [s]')
axs1[0,0].set_ylabel('${\Omega [rad~s^{-1}]}$')
axs1[0,0].grid()

axs1[0,1].plot(t, phi_rot, 'r-', label='phi_rot')
axs1[0,1].plot(t, phi_stat, 'g-', label='phi_stat')
axs1[0,1].legend(loc='best')
axs1[0,1].set_xlabel('t [s]')
axs1[0,1].set_ylabel('${\Phi [rad]}$')
axs1[0,1].grid()

axs1[0,2].plot(t, piezo_obj.F_p(voltage(t), consts['r_P'] * phi_stat))
axs1[0,2].set_xlabel('t [s]')
axs1[0,2].set_ylabel('F [N]')
axs1[0,2].set_title('Piezo force')
axs1[0,2].grid()

axs1[1,0].plot(t, F_F(get_v(omega_stat, omega_rot)))
axs1[1,0].set_xlabel('t [s]')
axs1[1,0].set_ylabel('F [N]')
axs1[1,0].set_title('Friction force')
axs1[1,0].grid()

axs1[1,1].plot(t, F_tot(t,phi_stat, omega_stat))
axs1[1,1].set_xlabel('t [s]')
axs1[1,1].set_ylabel('F [N]')
axs1[1,1].set_title('Tot force')
axs1[1,1].grid()

axs1[1,2].plot(t, phi_stat*consts['r_P'])
axs1[1,2].set_xlabel('t [s]')
axs1[1,2].set_ylabel('x [m]')
axs1[1,2].set_title('Piezo displacement')
axs1[1,2].grid()

fig2, axs2 = plt.subplots(2, 3, figsize=(20, 10))
axs2[0,0].plot(t, omega_rot*10., 'r-', label='omega_rot (x10)')
axs2[0,0].plot(t, omega_stat, 'g-', label='omega_stat')
axs2[0,0].plot(t, voltage(t)/5, label='voltage pulse (arb. scale)')
axs2[0,0].legend(loc='best')
axs2[0,0].set_xlabel('t [s]')
axs2[0,0].set_ylabel('${\Omega [rad~s^{-1}]}$')
axs2[0,0].grid()

axs1[0,1].plot(t, phi_rot, 'r-', label='phi_rot')
axs1[0,1].plot(t, phi_stat, 'g-', label='phi_stat')
axs1[0,1].legend(loc='best')
axs1[0,1].set_xlabel('t [s]')
axs1[0,1].set_ylabel('${\Phi [rad]}$')
axs1[0,1].grid()

axs2[0,2].plot(t, piezo_obj.F_p(voltage(t), consts['r_P'] * phi_stat),label='piezo force')
axs2[0,2].plot(t, voltage(t)/5, label='voltage pulse (arb. scale)')
axs2[0,2].plot(t, phi_stat*2E5, 'g-', label='phi_stat (arb. scale)')
axs2[0,2].plot(t, F_p_old(voltage(t)), label='piezo force old')
axs2[0,2].legend(loc='best')
axs2[0,2].set_xlabel('t [s]')
axs2[0,2].set_ylabel('F [N]')
axs2[0,2].set_title('Piezo force')
axs2[0,2].grid()

axs2[1,0].plot(t, F_F(get_v(omega_stat, omega_rot)), label='friction force')
axs2[1,0].plot(t, omega_rot-omega_stat, 'r-', label='omega_rot-omega_stat (arb. scale)')
axs2[1,0].legend(loc='best')
axs2[1,0].set_xlabel('t [s]')
axs2[1,0].set_ylabel('F [N]')
axs2[1,0].set_title('Friction force')
axs2[1,0].grid()

axs2[1,1].plot(t, F_tot(t,phi_stat, omega_stat), label='total force')
axs2[1,1].plot(t, piezo_obj.F_p(voltage(t), consts['r_P'] * phi_stat),label='piezo force')
axs2[1,1].plot(t, F_mech(phi_stat, omega_stat),label='mech force')
axs2[1,1].plot(t, voltage(t)/5, label='voltage pulse (arb. scale)')
axs2[1,1].legend(loc='best')
axs2[1,1].set_xlabel('t [s]')
axs2[1,1].set_ylabel('F [N]')
axs2[1,1].set_title('Tot force')
axs2[1,1].grid()


plt.tight_layout()
plt.show()


