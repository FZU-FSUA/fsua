import matplotlib.pyplot as plt
import numpy as np

markersize = 9

profile = []


def return_double_test(params, T, P, first_nom=True, test='ftest', turn_off=True):
    output_nom = []
    output_red = []
    output_nom.append({'T': T, 'P': P, 'nom_state': 1, 'red_state': 0})
    output_nom.append({'T': T, 'P': P, 'nom_proc': test})
    output_nom.append({'T': T, 'P': P, 'nom_state': 0, 'red_state': 0})

    output_red.append({'T': T, 'P': P, 'red_state': 1, 'nom_state': 0})
    output_red.append({'T': T, 'P': P, 'red_proc': test})
    output_red.append({'T': T, 'P': P, 'red_state': 0, 'nom_state': 0})

    if first_nom:
        output = output_nom + output_red
    else:
        output = output_red + output_nom

    if not turn_off:
        output.pop()

    return output


def return_single_test(params, T, P, which='nom', test='ftest', turn_off=True):
    output = []
    output.append({'T': T, 'P': P, '{}_state'.format(which): 1, 'red_state': 0})
    output.append({'T': T, 'P': P, '{}_proc'.format(which): test})
    if turn_off:
        output.append({'T': T, 'P': P, '{}_state'.format(which): 0, 'red_state': 0})

    return output


def process_profile(params, profile):
    axt = plt.gca()
    axp = axt.twinx()

    state = {'t': 0, 'nom_state': 0, 'red_state': 0, 'P': params['P_nom'], 'T': params['T_nom'], 'c': 'k'}
    last_state = state.copy()
    legends = {}
    for i, row in enumerate(profile):
        if 'nom_state' in row:
            state['nom_state'] = row['nom_state']
        if 'red_state' in row:
            state['red_state'] = row['red_state']
        if (state['nom_state'] == 0 and state['red_state'] == 0):
            state['c'] = 'k'
        elif state['nom_state'] == 1:
            state['c'] = 'g'
        elif state['red_state'] == 1:
            state['c'] = 'b'

        if 'T' in row:
            state['T'] = row['T']
        if 'P' in row:
            state['P'] = row['P']
        if 'nom_state' in row:
            state['nom_state'] = row['nom_state']
        if 'red_state' in row:
            state['red_state'] = row['red_state']

        dt_temperature = abs(state['T'] - last_state['T']) / params['T_change']
        dt_pressure = abs(np.log10(state['P'] / last_state['P'])) * params['P_change']
        dt_dwell = 0
        if ('nom_proc' in row and row['nom_proc'] == 'ptest') or (
                'red_proc' in row and row['red_proc'] == 'ptest'):
            dt_dwell = params['perf_dwell_time']
        elif ('nom_proc' in row and row['nom_proc'] == 'ftest') or (
                'red_proc' in row and row['red_proc'] == 'ftest'):
            dt_dwell = params['functional_dwell_time']
        dt = max([dt_temperature, dt_pressure, dt_dwell, state['dt'] if 'dt' in state else 5])
        state['t'] = state['t'] + dt

        x = [last_state['t'], state['t']]
        T = [last_state['T'], state['T']]
        p = [last_state['P'], state['P']]
        mean_x = np.mean(x)
        mean_p = np.mean(p)
        mean_T = np.mean(T)

        axt.plot(x, T, color=last_state['c'])
        if state['nom_state'] == 1 and last_state['nom_state'] == 0:  # switch on
            line = axt.plot([mean_x], [mean_T], marker="d", color=state['c'], markersize=markersize)
            legend = 'switch on nominal'
            legends[legend + state['c']] = {'element': line, 'legend': legend}
        elif state['nom_state'] == 0 and last_state['nom_state'] == 1:  # switch off
            line = axt.plot([mean_x], [mean_T], marker="|", color=state['c'], markersize=markersize * 2)
            legend = 'switch off'
            legends[legend + state['c']] = {'element': line, 'legend': legend}

        if state['red_state'] == 1 and last_state['red_state'] == 0:  # switch on
            line = axt.plot([mean_x], [mean_T], 'd', color=state['c'], markersize=markersize)
            legend = 'switch on redundant'
            legends[legend + state['c']] = {'element': line, 'legend': legend}
        elif state['red_state'] == 0 and last_state['red_state'] == 1:  # switch off
            line = axt.plot([mean_x], [mean_T], marker="|", color=state['c'], markersize=markersize * 2)
            legend = 'switch off'
            legends[legend + state['c']] = {'element': line, 'legend': legend}

        if state['nom_state'] == 1 and 'nom_proc' in row and row['nom_proc'] == "ftest":
            line = axt.plot([x[1]], [T[1]], marker="*", color=state['c'], markersize=markersize)
            legend = 'functional test nominal'
            legends[legend + state['c']] = {'element': line, 'legend': legend}
        if state['red_state'] == 1 and 'red_proc' in row and row['red_proc'] == "ftest":
            line = axt.plot([x[1]], [T[1]], marker="*", color=state['c'], markersize=markersize)
            legend = 'functional test redundant'
            legends[legend + state['c']] = {'element': line, 'legend': legend}

        if state['nom_state'] == 1 and 'nom_proc' in row and row['nom_proc'] == "ptest":
            line = axt.plot([x[1]], [T[1]], marker="X", color=state['c'], markersize=markersize)
            legend = 'functional and performance test nominal'
            legends[legend + state['c']] = {'element': line, 'legend': legend}
        if state['red_state'] == 1 and 'red_proc' in row and row['red_proc'] == "ptest":
            line = axt.plot([x[1]], [T[1]], marker="X", color=state['c'], markersize=markersize)
            legend = 'functional and performance test redundant'
            legends[legend + state['c']] = {'element': line, 'legend': legend}

        last_state = state.copy()
        lp = axp.plot(x, p, 'r-')
        legends['lp'] = {'element': lp, 'legend': 'pressure'}

    axp.set_yscale("log")

    legends = dict(sorted(legends.items(), key=lambda item: item[1]['legend']))
    a1 = [a['element'][0] for a in legends.values()]
    a2 = [a['legend'] for a in legends.values()]

    plt.legend(a1, a2, loc='lower right')
    axt.set_xlabel('t [min]')
    axt.set_ylabel('T [°C]')
    axp.set_ylabel('p [Pa]')

    axt.set_yticks(np.arange(-30, 60, 10))
    axt.set_yticks(np.arange(-30, 60, 5), minor=True)
    axt.grid(which='both', axis='y')


def build_profile(params):
    profile = []

    # ambient temperature, air
    profile += [{'T': params['T_nom'], 'P': params['P_nom'], 'nom_state': 0, 'red_state': 0}]
    profile += return_single_test(params, params['T_nom'], params['P_nom'], test='ptest')

    # pump
    profile += 2 * [{'T': params['TNO_max'], 'P': params['P_min']}]

    # first test at TO_max
    profile += [{'T': params['TO_max'], 'P': params['P_min']}]
    profile += return_single_test(params, params['TO_max'], params['P_min'], test='ptest')

    # now go to TNO_min
    profile += 2 * [{'T': params['TNO_min'], 'P': params['P_min']}]

    # now two TSO_min->TO_min
    profile += [{'T': params['TSO_min'], 'P': params['P_min']}]
    profile += [{'T': params['TSO_min'], 'P': params['P_min'], 'nom_state': 1}]
    profile += [{'T': params['TSO_min'], 'P': params['P_min'], 'nom_state': 1, 'nom_proc': 'ftest'}]
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 1}]
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 1, 'nom_proc': 'ptest'}]
    # profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 0}]

    # now (n-1) nominal cycles

    cycles = int((params['n'] - 1))
    for i in range(0, cycles):
        profile += return_single_test(
            params,
            params['TO_max'],
            params['P_min'],
            test='ftest' if i < cycles - 1 else 'ptest'
        )
        profile += [{'T': params['TO_min'], 'P': params['P_min']}]
        profile += return_single_test(
            params,
            params['TO_min'],
            params['P_min'],
            test='ftest' if i < cycles - 1 else 'ptest',
            turn_off=False

        )

    # back at the air
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 0}]
    profile += [{'T': params['T_nom'], 'P': params['P_min'], 'nom_state': 0}]
    profile += [{'T': params['T_nom'], 'P': params['P_nom'], 'nom_state': 0}]
    profile += return_single_test(params, params['T_nom'], params['P_nom'], test='ptest')

    return profile


def build_profile_redundancy(params):
    profile = []

    # ambient temperature, air
    profile += [{'T': params['T_nom'], 'P': params['P_nom'], 'nom_state': 0, 'red_state': 0}]
    profile += return_double_test(params, params['T_nom'], params['P_nom'], first_nom=True, test='ptest')

    # pump
    profile += 2 * [{'T': params['TNO_max'], 'P': params['P_min']}]

    # first test at TO_max
    profile += [{'T': params['TO_max'], 'P': params['P_min']}]
    profile += return_double_test(params, params['TO_max'], params['P_min'], first_nom=True, test='ptest')

    # now go to TNO_min
    profile += 2 * [{'T': params['TNO_min'], 'P': params['P_min']}]

    # now two TSO_min->TO_min
    profile += [{'T': params['TSO_min'], 'P': params['P_min']}]
    profile += [{'T': params['TSO_min'], 'P': params['P_min'], 'nom_state': 1}]
    profile += [{'T': params['TSO_min'], 'P': params['P_min'], 'nom_state': 1, 'nom_proc': 'ftest'}]
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 1}]
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 1, 'nom_proc': 'ptest'}]
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 0}]

    profile += [{'T': params['TSO_min'], 'P': params['P_min']}]
    profile += [{'T': params['TSO_min'], 'P': params['P_min'], 'red_state': 1}]
    profile += [{'T': params['TSO_min'], 'P': params['P_min'], 'red_state': 1, 'red_proc': 'ftest'}]
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'red_state': 1}]
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'red_state': 1, 'red_proc': 'ptest'}]

    # now temperature rise to TMax with powwered off
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'red_state': 0, 'nom_state': 0}]
    profile += [{'T': params['TO_max'], 'P': params['P_min']}]
    profile += return_double_test(params, params['TO_max'], params['P_min'], first_nom=True, test='ftest')
    profile += [{'T': params['TO_min'], 'P': params['P_min']}]
    profile += return_double_test(params, params['TO_min'], params['P_min'], first_nom=True, test='ftest',
                                  turn_off=False)

    # now (n-2)/2 nominal cycles

    cycles = int((params['n'] - 2) / 2)
    for i in range(0, cycles):
        profile += [{'T': params['TO_max'], 'P': params['P_min'], 'red_state': 1}]
        profile += return_double_test(
            params,
            params['TO_max'],
            params['P_min'],
            first_nom=False,
            test='ftest'
        )
        profile += [{'T': params['TO_min'], 'P': params['P_min']}]
        profile += return_double_test(
            params,
            params['TO_min'],
            params['P_min'],
            first_nom=i < cycles - 1,
            test='ftest',
            turn_off=False
        )

    cycles = int((params['n'] - 2) / 2)
    for i in range(0, cycles):
        profile += [{'T': params['TO_max'], 'P': params['P_min'], 'nom_state': 1}]
        profile += return_double_test(
            params,
            params['TO_max'],
            params['P_min'],
            first_nom=True,
            test='ftest' if i < cycles - 1 else 'ptest'
        )
        profile += [{'T': params['TO_min'], 'P': params['P_min']}]
        profile += return_double_test(
            params,
            params['TO_min'],
            params['P_min'],
            first_nom=False,
            test='ftest' if i < cycles - 1 else 'ptest',
            turn_off=False
        )

    # now the last
    # profile += [{'T': params['TO_min'], 'P': params['P_min']}]
    # profile += return_double_test(
    #     params,
    #     params['TO_min'],
    #     params['P_min'],
    #     first_nom=not (i < cycles - 1),
    #     test='ftest' if i < cycles - 1 else 'ptest',
    #     turn_off=False
    # )

    # back at the air
    profile += [{'T': params['TO_min'], 'P': params['P_min'], 'nom_state': 0, 'red_state': 0}]
    profile += [{'T': params['T_nom'], 'P': params['P_min'], 'nom_state': 0, 'red_state': 0}]
    profile += [{'T': params['T_nom'], 'P': params['P_nom'], 'nom_state': 0, 'red_state': 0}]
    profile += return_double_test(params, params['T_nom'], params['P_nom'], first_nom=True, test='ptest')

    return profile
