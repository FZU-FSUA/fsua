# lets try y''(t) + b*y'(t) + c*sin(y(t)) = 0
# y0=y(t)
# y1=y'(t)
# y2=y''(t)
# then
# y0'=y1
# y1'=-b*y1-c*sin(y0)

import matplotlib.pyplot as plt
from scipy.integrate import odeint
import numpy as np

def fce(y, t, b, c):
    y0, y1 = y
    dydt = [y1, -b*y1 - c*np.sin(y0)]
    return dydt

b = 0.25
c = 5.0
y_start = [np.pi - 0.1, 0.0]
t = np.linspace(0, 30, 1001)

sol = odeint(fce, y_start, t, args=(b, c))

plt.plot(t, sol[:, 0], 'b', label='y(t)')
plt.plot(t, sol[:, 1], 'g', label='y\'(t)')
plt.legend(loc='best')
plt.xlabel('t')
plt.grid()
plt.show()