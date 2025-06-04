import numpy as np
import matplotlib.pyplot as plt

INC_test_mass = 0.755  # g
SS316L_test_mass = 0.600  # g

# use the following magnetic moment densities:
INC_moment_density = 2.8e-4 / INC_test_mass  # mAm2 / g
SS316L_moment_density = 3.4e-3 / SS316L_test_mass  # mAm2 / g

# remagnetization
earth_T = 65e-6  # Tesla, earth magnetic field, 1T = 1e4 Oe
earth_Oe = earth_T / 1e-4
INC_mag_hardness = (19 * 0.0031) / (135 * 30.1) / INC_test_mass  # mAm2 / Oe / g
SS316L_mag_hardness = (23 * 0.0031) / (50 * 30.1) / SS316L_test_mass  # mAm2 / Oe / g

# now electronic
electronic_types = []
electronic_types.append({'name': 'JFET', 'mass': 1, 'moment_density': 0.27, 'amount': 6, 'hardness': 0.517385 / 53 * 0.27/0.188})
electronic_types.append({'name': 'RHR64', 'mass': 1, 'moment_density': 0.188, 'amount': 2, 'hardness': 0.517385 / 53})

# generate mass array
mass = []
density = []
hardness = []
for row in electronic_types:
    mass = mass + [row['mass']] * row['amount']
    density = density + [row['moment_density']] * row['amount']
    hardness = hardness + [row['hardness']] * row['amount']
tot_mass = sum(mass)


# function for monte carlo simulation
def simulate_moments(mass_array: list, moment_density:list, runs: int = 100000):
    moment_norm = np.array(moment_density) * np.array(mass_array)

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


moments_degauss = simulate_moments(mass_array=mass, moment_density=density)
earth_random = simulate_moments(mass_array=mass, moment_density=np.array(hardness) * earth_Oe)
earth = np.sum(np.array(mass) * np.array(hardness) * earth_Oe)

print("RANDOM, after max. magnetization")
print("99.99% percentile: {} mAm2".format(np.percentile(moments_degauss, 99.99)))

print("EARTH magnetization worst case, after degausing")
print("{} mAm2".format(earth))

print("EARTH magnetization, random, after degausing")
print("99.99% percentile: {} mAm2".format(np.percentile(earth_random, 99.99)))

plt.hist(moments_degauss)
plt.xlabel('Magnetic moment [mAm2]')
plt.ylabel('Counts')
plt.show()
