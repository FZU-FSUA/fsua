from scipy.integrate import ode
from scipy import interpolate
import numpy as np


class PreloadedPiezo:
    # This model of the preloaded piezo neglects the spring constant of the preload spring (in our case, the frame legs).
    # This approximation should be OK, as the theoretical maximum difference introduced by accounting for the
    # preload spring stiffness is k_mech*dL_fs = 0.74 N, which is small compared to the forces involved.
    
    def __init__(self, F_block, dL_fs, F_piezo_preload, V_fs):
        #preload force, assumed constant, no spring (legs) stiffness taken into account
        self.F_piezo_preload = F_piezo_preload
        # piezo stiffness
        kp = F_block / dL_fs

        # How much the piezo is compresses by the preload force. This is a negative number, when there is no preload force it is 0.
        # When preload force is applied the piezo is compressed and therefore now its size is smaller then the nominal, i.e. the negative number
        self.L_pre = -self.F_piezo_preload / kp

        # Max achievable force with preloaded piezo
        self.F_max = F_block - self.F_piezo_preload

        # The effective stiffness of the preloaded piezo
        self.kp_pre = self.F_max / dL_fs

        # Electrical stiffness
        self.kv = V_fs / dL_fs

    def F_p(self, voltage: float, displacement: float) -> float:
        # because the displacement used in the force calculation goes from self.L_pre (negative number) to dL_fs + self.L_pre
        displacement = displacement + self.L_pre

        L_static = self.L_pre + voltage / self.kv
        F_eff = (L_static - displacement) * self.kp_pre
        # the force cannot more negative than the preload
        # the force cannot exceed the blocing force (reduced by the preload force) - this should not happen, but added for numerical safety
        return np.clip(F_eff, -self.F_piezo_preload, self.F_max)


class SlipStick:
    def __init__(self):
        self.consts = {
            # geometry definition
            'F_preload': 20,  # N
            'r_F': 7.85e-3,  # m
            'r_P': 11.1e-3,  # m
            'N_P': 4,  # how many piezos are operational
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
            't_end': 0.5e-2,  # s
            't_step': 1.0e-7,  # s
        }
        self.v_interp = None
        self.piezo = None

    def set_param(self, param_name: str, param_value: float):
        self.consts[param_name] = param_value

    def scale_param(self, param_name: str, scale: float):
        self.consts[param_name] *= scale
        return self.consts[param_name]

    def __initialize__(self):
        self.v_interp = interpolate.interp1d(
            self.consts['V_x'],
            self.consts['V_y'],
            kind='linear',
            bounds_error=False,
            fill_value=0.0
        )
        self.piezo = PreloadedPiezo(self.consts['F_block'], self.consts['dL_fs'], self.consts['F_piezo_preload'],
                                    self.consts['V_fs'])

    def voltage(self, t):
        return self.v_interp(np.mod(t, (1.0 / self.consts['freq'])))

    def get_v(self, omega_stat: float, omega_rot: float) -> float:
        # gets actual velocity difference used in friction calculation
        return self.consts['r_F'] * (omega_stat - omega_rot)

    def F_F(self, v: float) -> float:
        # friction force calculation, based on https://space-cas-cz.atlassian.net/wiki/spaces/LISA/pages/369000449/SlipStick+simulation#2023-11-28---Simulation-in-Matlab-Simulink
        vst = self.consts['v_brk'] * np.sqrt(2)
        vcoul = self.consts['v_brk'] / 10.0
        output = self.consts['F_preload'] * (
                np.sqrt(2.0 * np.e) * (self.consts['f_brk'] - self.consts['f_c']) * np.exp(-(v / vst) ** 2) * v / vst
                + self.consts['f_c'] * np.tanh(v / vcoul)
        ) + self.consts['f'] * v
        return output

    def F_mech(self, phi_stat: float, omega_stat: float) -> float:
        # reaction force of the mechanism
        return - self.consts['k_mech'] * self.consts['r_P'] * phi_stat * self.consts['N_P'] - self.consts['damping'] * \
            self.consts['r_P'] * omega_stat * self.consts['N_P']

    def F_tot(self, t: float, phi_stat: float, omega_stat: float) -> float:
        # total force given by piezos and mechanism, return N
        # return consts['N_P'] * F_p(voltage(t)) + F_mech(phi_stat, omega_stat)
        return self.consts['N_P'] * self.piezo.F_p(self.voltage(t), self.consts['r_P'] * phi_stat) + self.F_mech(
            phi_stat, omega_stat)

    def F_p_old(self, voltage: float) -> float:
        # single piezo force at given voltage, return N
        kp = self.consts['F_block'] / self.consts['dL_fs']
        output = (self.consts['F_block'] - self.consts['F_piezo_preload']) * (
                1.0 - kp / (kp + self.consts['k_mech'])) * voltage / self.consts['V_fs']
        return output

    def dF(self, t: float, y: np.ndarray):
        phi_rot, omega_rot, phi_stat, omega_stat = y
        v = self.get_v(omega_stat, omega_rot)
        dydt = [
            omega_rot,
            self.F_F(v) * self.consts['r_F'] / self.consts['J_rot'],
            omega_stat,
            (
                    self.F_tot(t, phi_stat, omega_stat) * self.consts['r_P']
                    - self.F_F(v) * self.consts['r_F']
            ) / self.consts['J_stat']
        ]
        return dydt

    def run(self):
        self.__initialize__()

        t = np.linspace(self.consts['t_start'], self.consts['t_end'],
                        int((self.consts['t_end'] - self.consts['t_start']) / self.consts['t_step']))
        phi_rot_ini = 0.0
        omega_rot_ini = 0.0
        phi_stat_ini = 0.0
        omega_stat_ini = 0.0
        t_start = self.consts['t_start']
        y_start = [phi_rot_ini, omega_rot_ini, phi_stat_ini, omega_stat_ini]

        r = ode(self.dF).set_integrator('zvode', method='bdf')
        r.set_initial_value(y_start, t_start)
        sol = []
        t = []

        old_ratio = -1
        while r.successful() and r.t < self.consts['t_end']:
            row = r.integrate(r.t + self.consts['t_step'])
            tp = r.t + self.consts['t_step']
            sol.append(row)
            t.append(tp)
            ratio = int(tp / self.consts['t_end'] * 100)
            if old_ratio != ratio:
                print(ratio)
                old_ratio = ratio
        sol = np.array(sol)

        t = np.array(t)
        omega_stat = np.real(sol[:, 3])
        omega_rot = np.real(sol[:, 1])
        phi_stat = np.real(sol[:, 2])
        phi_rot = np.real(sol[:, 0])

        return t, phi_rot, omega_rot, phi_stat, omega_stat
