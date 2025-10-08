import numpy as np
import matplotlib.pyplot as plt

def getVert():
    """Gets vertical polarization
    """
    return np.array([[0], [1]], 'float32')


def getHoriz():
    """Gets horizontal polarization
    """
    return np.array([[1], [0]], 'float32')


def getLambda2(theta=0.0):
    """
    Modifies the jones vector by passing through the Lambda/2 waveplate
    :param theta: is angle between fast axis and horizontal (x) axis in degrees
    """
    return np.exp(-1j*np.pi/2.0) * np.array([
        [np.cos(np.deg2rad(theta)) ** 2 - np.sin(np.deg2rad(theta)) ** 2, 2 * np.cos(np.deg2rad(theta)) * np.sin(np.deg2rad(theta))],
        [2 * np.cos(np.deg2rad(theta)) * np.sin(np.deg2rad(theta)), -(np.cos(np.deg2rad(theta)) ** 2 - np.sin(np.deg2rad(theta)) ** 2)],
    ])

def getTheta(y,x):
    """Gets polarization angle
    :return angle in degrees, relative to x-axis
    """
    angle=np.rad2deg(np.arctan2(y, x))
    return np.rad2deg(np.arctan(np.tan(np.deg2rad(angle))))

def getOutput(theta1, theta2, input_polarization=None):
    """Calculates angles of the beam polarization in front of the FSUA, in between optical elements and behind the FSUA
    :param theta1: fast axis angle of the first optical element, relative to x-axis
    :param theta2: fast axis angle of the second optical element, relative to x-axis
    :param input_polarization: polarization vector, if None, vertical polarization is assumed
    :returns before, between, after in degrees
    """
    if input_polarization is None:
        input=getVert()
    else:
        input=input_polarization
    M1=getLambda2(theta1)
    M2=getLambda2(theta2)
    behind_first=np.matmul(M1,input)
    a0=getTheta(np.real(input[1]), np.real(input[0]))
    a1=getTheta(np.real(behind_first[1]), np.real(behind_first[0]))
    behind_second=np.matmul(M2,behind_first)
    a2 = getTheta(np.real(behind_second[1]), np.real(behind_second[0]))

    return a0[0], a1[0], a2[0]

theta1=-40
theta2=50
dtheta=np.linspace(-45,45,90)
angle_t1=[getOutput(theta1+dt, theta2)[2] for dt in dtheta]
angle_t2=[getOutput(theta1, theta2+dt)[2] for dt in dtheta]

plt.plot(dtheta, angle_t1, label='rotate with opt1')
plt.plot(dtheta, angle_t2, label='rotate with opt2')
plt.xlabel('opt rotation [deg]')
plt.ylabel('polarization angle [deg]')
plt.legend()
plt.show()