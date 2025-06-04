import numpy as np
import matplotlib.pyplot as plt

def getVert():
    return np.array([[0], [1]], 'float32')


def getHoriz():
    return np.array([[1], [0]], 'float32')


def getLambda2(theta=0.0):
    """
    :param theta: is angle between fast axis and horizontal (x) axis
    """
    return np.exp(-1j*np.pi/2.0) * np.array([
        [np.cos(theta) ** 2 - np.sin(theta) ** 2, 2 * np.cos(theta) * np.sin(theta)],
        [2 * np.cos(theta) * np.sin(theta), -(np.cos(theta) ** 2 - np.sin(theta) ** 2)],
    ])

theta1=np.pi/4.0
theta2=np.pi/3.0

def getTheta(y,x):
    angle=np.arctan2(y, x)
    return np.arctan(np.tan(angle))

def getOutput(theta1, theta2):
    input=getVert()
    M1=getLambda2(theta1)
    M2=getLambda2(theta2)
    behind_first=np.matmul(M1,input)
    a0=getTheta(np.real(input[1]), np.real(input[0]))
    a1=getTheta(np.real(behind_first[1]), np.real(behind_first[0]))
    behind_second=np.matmul(M2,behind_first)
    a2 = getTheta(np.real(behind_second[1]), np.real(behind_second[0]))

    return a0, a1, a2


x=np.linspace(0, np.pi/4, 100)
y=np.array([getOutput(theta1+x, theta2-x)[2][0] for x in x])

plt.plot(x*180/3.14, y*180/3.14)
plt.show()