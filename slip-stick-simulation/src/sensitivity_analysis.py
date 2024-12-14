from Model import SlipStick
import matplotlib.pyplot as plt
from matplotlib import cm
import numpy as np
import pickle

filename = 'simulation.pickle'

f_nom = 0.1
F_nom = 20
rise_nom = 10

# different options to be simulated
f_options = [0.01, 0.05, 0.1, 0.2] # friction coeff
preload_options = [10, 20, 30, 40] # preload in N
rise_options = [5, 8, 10, 12, 15, 20] # rise time in ms

try:
    # raise Exception("nene")
    with open(filename, 'rb') as f:
        data = pickle.load(f)
        f_a = data['f_a']
        F_a = data['F_a']
        rise_a = data['rise_a']
        speeds_a = data['speeds_a']
except:
    speeds = []
    f_a, F_a, rise_a = np.meshgrid(f_options, preload_options, rise_options, indexing='ij')

    for i, (f, F, rise) in enumerate(zip(f_a.flatten().tolist(), F_a.flatten().tolist(), rise_a.flatten())):
        a = SlipStick()
        x = [0e-6, rise * 1.0e-6, 2 * rise * 1.0e-6, 200.0e-6]
        y = [0, 0, 60, 0]
        a.set_param('V_x', x)
        a.set_param('V_y', y)

        ratio = f / f_nom
        a.set_param('f_brk', f)
        a.scale_param('f_c', ratio)

        a.set_param('F_preload', F)

        t, phi_rot, omega_rot, phi_stat, omega_stat = a.run()
        speed = np.rad2deg(np.abs(phi_rot[-1] / t[-1]))
        speeds.append(speed)

        print("{i} / {l}".format(i=i, l=np.prod(f_a.shape)))

    speeds_a = np.array(speeds).reshape(f_a.shape)

    data = {'f_a': f_a, 'F_a': F_a, 'rise_a': rise_a, 'speeds_a': speeds_a}
    with open(filename, 'wb') as f:
        pickle.dump(data, f)


def show_at_f(row, subplot):
    ax = fig.add_subplot(subplot, projection="3d")
    surf = ax.plot_surface(
        X=F_a[row, :, :].squeeze(),
        Y=rise_a[row, :, :].squeeze(),
        Z=speeds_a[row, :, :].squeeze(),
        cmap=cm.coolwarm,
        antialiased=False
    )
    ax.set_xlabel('preload F [N]')
    ax.set_ylabel('rise [ms]')
    ax.set_zlabel('speed [deg/s]')
    ax.set_title('Speed @ f={0:.2f}'.format(f_a[row, 0, 0]))
    fig.colorbar(surf, shrink=0.5, aspect=5)


def show_at_F(row, subplot):
    ax = fig.add_subplot(subplot, projection="3d")
    surf = ax.plot_surface(
        X=f_a[:, row, :].squeeze(),
        Y=rise_a[:, row, :].squeeze(),
        Z=speeds_a[:, row, :].squeeze(),
        cmap=cm.coolwarm,
        antialiased=False
    )
    ax.set_xlabel('friction f [1]')
    ax.set_ylabel('rise [ms]')
    ax.set_zlabel('speed [deg/s]')
    ax.set_title('Speed @ F={0:.2f}'.format(F_a[0, row, 0]))
    fig.colorbar(surf, shrink=0.5, aspect=5)


fig = plt.figure()

ax = fig.add_subplot(231, projection="3d")
b = ax.scatter(xs=f_a.flatten(), ys=F_a.flatten(), zs=rise_a.flatten(), c=speeds_a.flatten())
ax.set_xlabel('friction [1]')
ax.set_ylabel('preload F [N]')
ax.set_zlabel('rise [ms]')
fig.colorbar(b, shrink=0.5, aspect=5)

show_at_f(0, 232)
show_at_f(1, 233)
show_at_f(2, 234)
show_at_f(3, 235)


fig = plt.figure()

ax = fig.add_subplot(231, projection="3d")
b = ax.scatter(xs=f_a.flatten(), ys=F_a.flatten(), zs=rise_a.flatten(), c=speeds_a.flatten())
ax.set_xlabel('friction [1]')
ax.set_ylabel('preload F [N]')
ax.set_zlabel('rise [ms]')
fig.colorbar(b, shrink=0.5, aspect=5)

show_at_F(0, 232)
show_at_F(1, 233)
show_at_F(2, 234)
show_at_F(3, 235)
# show_at_F(4, 236)

plt.show()
