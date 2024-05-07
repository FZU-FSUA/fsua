import numpy as np
import matplotlib.pyplot as plt

# use the following magnetic moment densities:
INC_moment_density = 2.8e-4 / 0.75  # mAm2 / g
SS316L_moment_density = 3.4e-3 / 1.0  # mAm2 / g

# first prepare list all screws
screw_types = []
screw_types.append({'name': 'M3x2', 'mass': 0.75, 'amount': 550})

# generate mass array
mass = []
for row in screw_types:
    mass = mass + [row['mass']] * row['amount']


# function for monte carlo simulation
def simulate_moments(mass_array: list, moment_density: float, runs: int = 100000):
    moment_norm = moment_density * np.array(mass_array)

    output = []
    for i in range(0, runs):
        # generate random directions
        unit = np.ones(len(moment_norm))
        phi = np.random.uniform(0.0 * unit, np.pi * 2 * unit)
        costheta = np.random.uniform(-unit, unit)
        theta = np.arccos(costheta)
        x = np.sin(theta) * np.cos(phi)
        y = np.sin(theta) * np.sin(phi)
        z = np.cos(theta)
        direction = np.array([x, y, z])
        moments = direction * np.tile(moment_norm, (3, 1))
        final_direction = np.sum(moments, axis=1)
        output.append(np.sqrt(np.sum(final_direction ** 2)))

    return np.array(output)


SS316L_moments = simulate_moments(mass_array=mass, moment_density=SS316L_moment_density)
INC_moments = simulate_moments(mass_array=mass, moment_density=INC_moment_density)

print("SS316L 99.99% percentile: {} mAm2".format(np.percentile(SS316L_moments, 99.99)))
print("Inconel 99.99% percentile: {} mAm2".format(np.percentile(INC_moments, 99.99)))

plt.subplot(211)
plt.hist(SS316L_moments)
plt.title('SS316L')

plt.subplot(212)
plt.title('Inconel')
plt.hist(INC_moments)

plt.show()