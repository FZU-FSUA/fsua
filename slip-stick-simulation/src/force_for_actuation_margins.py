from Model import SlipStick
import matplotlib.pyplot as plt
import numpy as np

a = SlipStick()
a.set_param('J_rot',1e-12) # no rotor
a.set_param('J_stat',8.66e-8+1.6e-06) # sum rotor and stator
a.set_param('f_brk',1e-5) # no friction
a.set_param('f_c',1e-5) # no friction
a.set_param('f',1e-5) # no friction

t, phi_rot, omega_rot, phi_stat, omega_stat = a.run()

# now calculate the force as dOmega_stat/dt*J_stat/r_piezo
domega_stat_dt=np.gradient(omega_stat,t)
force=domega_stat_dt*a.consts['J_stat']/a.consts['r_P']

plt.subplot(211)
plt.plot(t,omega_stat)
plt.title('Stator angular velocity')

plt.subplot(212)
plt.plot(t,force)
plt.title('Force')

plt.show()


