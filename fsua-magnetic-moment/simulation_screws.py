import numpy as np
import matplotlib.pyplot as plt

INC_test_mass = 0.755 # g
SS316L_test_mass = 0.600 # g

# use the following magnetic moment densities:
INC_moment_density = 2.8e-4 / INC_test_mass  # mAm2 / g
SS316L_moment_density = 3.4e-3 / SS316L_test_mass  # mAm2 / g

# remagnetization
earth_T = 65e-6  # Tesla, earth magnetic field, 1T = 1e4 Oe
earth_Oe = earth_T / 1e-4
INC_mag_hardness = (19 * 0.0031) / (135 * 30.1) / INC_test_mass  # mAm2 / Oe / g
SS316L_mag_hardness = (23 * 0.0031) / (50 * 30.1) / SS316L_test_mass  # mAm2 / Oe / g

# first prepare list all screws
screw_types = []
screw_types.append({'name': 'ISO 4762 M3x10 - pedestal', 'mass': 0.9, 'amount': 4})
screw_types.append({'name': 'ISO 4762 M3x8 - halves together', 'mass': 0.8, 'amount': 4})
screw_types.append({'name': '2x4 pins', 'mass': 8*0.4*0.2**2/4*3.14, 'amount': 8})
screw_types.append({'name': 'M2x4 - holding pigtail clamps', 'mass': 0.175, 'amount': 4})
screw_types.append({'name': 'M3x6 - holding PCBs', 'mass': 0.7, 'amount': 12})
screw_types.append({'name': 'M2x12 - holding FF', 'mass': 0.355, 'amount': 8})
screw_types.append({'name': 'M3x6 - holding PCB from outside', 'mass': 0.7, 'amount': 4})

# now electronic
electronic_types=[]
electronic_types.append({'name': 'TODO', 'mass':0, 'amount':0})

# generate mass array
mass = []
for row in screw_types:
    mass = mass + [row['mass']] * row['amount']
tot_mass = sum(mass)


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


SS316L_moments_degauss = simulate_moments(mass_array=mass, moment_density=SS316L_moment_density)
INC_moments_degauss = simulate_moments(mass_array=mass, moment_density=INC_moment_density)

SS316L_earth_random = simulate_moments(mass_array=mass, moment_density=SS316L_mag_hardness * earth_Oe)
INC_earth_random = simulate_moments(mass_array=mass, moment_density=INC_mag_hardness * earth_Oe)

SS316L_earth = tot_mass * SS316L_mag_hardness * earth_Oe
INC_earth = tot_mass * INC_mag_hardness * earth_Oe

print("RANDOM, after max. magnetization")
print("SS316L 99.99% percentile: {} mAm2".format(np.percentile(SS316L_moments_degauss, 99.99)))
print("Inconel 99.99% percentile: {} mAm2".format(np.percentile(INC_moments_degauss, 99.99)))

print("EARTH magnetization worst case, after degausing")
print("SS316L: {} mAm2".format(SS316L_earth))
print("Inconel: {} mAm2".format(INC_earth))

print("EARTH magnetization, random, after degausing")
print("SS316L 99.99% percentile: {} mAm2".format(np.percentile(SS316L_earth_random, 99.99)))
print("Inconel 99.99% percentile: {} mAm2".format(np.percentile(INC_earth_random, 99.99)))

plt.subplot(211)
plt.hist(SS316L_moments_degauss)
plt.xlabel('Magnetic moment [mAm2]')
plt.ylabel('Counts')
plt.title('SS316L')

plt.subplot(212)
plt.title('Inconel')
plt.xlabel('Magnetic moment [mAm2]')
plt.ylabel('Counts')
plt.hist(INC_moments_degauss)

plt.show()
