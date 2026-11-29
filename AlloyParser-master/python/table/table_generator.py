__author__ = 'Kaiyuan_Wang'

import os
import re
from glob import glob

from plot_util import *


def generate_models_info_table(path):
    """
    Generate the model info table to show the basic information of each model.
    :param path:
    :return:
    """
    content = '\\begin{tabular}{' + '|r' * 5 + '|}\n'
    content += '\hline\n'
    # content += '\TModel & \TLOC & \TASTNum & \TNEqMuNum & \TEqMuNum & \TGenTime \\\\ \hline\n'
    # content += '\TModel & \TLOC & \TASTNum & \TFirstMuNum & \TTestNum & \TSecondMuNum \\\\ \hline\n'
    content += '\TModel & \TASTNum & \TFirstMuNum & \TTestNum & \TSecondMuNum \\\\ \hline\n'
    for model in MODELS:
        # content += '\UseMacro{' + model + '} & \UseMacro{' + model + '_LOC} & \UseMacro{' + model + '_AST_NUM} & \UseMacro{' + model + '_NonEquivMutantNum} & \UseMacro{' + model + '_EquivMutantNum} & \UseMacro{' + model + '_GEN_TIME} \\\\ \hline\n'
        content += '\UseMacro{' + model + '} & \UseMacro{' + model + '_AST_NUM} & \UseMacro{' + model + '_FirstOrderNonEquivMutantNum} & \UseMacro{' + model + '_FirstOrderNonEquivMutantNum} & \UseMacro{' + model + '_SecondOrderMutantNum} \\\\ \hline\n'
    content += '\end{tabular}'
    write(content, path)


def generate_effectiveness_table(order_number, experiment_dir, effectiveness_stats_number_path,
                                 effectiveness_stats_table_path):
    """
    Generate the effectiveness table to show the effectiveness of AlloyFL using Ochiai formula with 100% test suite.
    :param order_number:
    :param experiment_dir:
    :param effectiveness_stats_number_path:
    :param effectiveness_stats_table_path:
    :return:
    """
    test_size = '100'
    data = collect_effectiveness_stats(order_number, experiment_dir, test_size, formulas=['ochiai'])['ochiai']
    # Generate table to show min, max, avg, median and std
    stats = ''
    content = '\\begin{tabular}{' + '|r' * 6 + '|}\n'
    content += '\hline\n'
    content += '\TModel & \TMinValue & \TMaxValue & \TMedianValue & \TAvgValue & \TStdValue \\\\ \hline\n'
    for model_name, values in data.items():
        effectiveness_scores = data[model_name]
        min_value = min(effectiveness_scores)
        max_value = max(effectiveness_scores)
        median_value = np.median(effectiveness_scores)
        avg_value = np.average(effectiveness_scores)
        std_value = np.std(effectiveness_scores)
        stats += '\DefMacro{' + model_name + '_Test' + test_size + '_Min}{' + '{0:.2f}'.format(min_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Test' + test_size + '_Max}{' + '{0:.2f}'.format(max_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Test' + test_size + '_Median}{' + '{0:.2f}'.format(median_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Test' + test_size + '_Avg}{' + '{0:.2f}'.format(avg_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Test' + test_size + '_Std}{' + '{0:.2f}'.format(std_value) + '}\n'
        if model_name == 'farmerFaulty':
            content += '\hline\n'
        content += '\UseMacro{' + model_name + '} & \UseMacro{' + model_name + '_Test' + test_size + '_Min} & \UseMacro{' + model_name + '_Test' + test_size + '_Max} & \UseMacro{' + model_name + '_Test' + test_size + '_Median} & \UseMacro{' + model_name + '_Test' + test_size + '_Avg} & \UseMacro{' + model_name + '_Test' + test_size + '_Std} \\\\ \hline\n'
    content += '\end{tabular}'
    write(stats, effectiveness_stats_number_path)
    write(content, effectiveness_stats_table_path)


def generate_effectiveness_vs_test_suite_size_plot(experiment_dir, effectiveness_plot_path):
    """
    Generate the effectiveness plot for all models with different test suite size.
    :param experiment_dir:
    :param effectiveness_plot_path:
    :return:
    """
    data = OrderedDict()
    test_sizes = range(10, 101, 10)
    for test_size in test_sizes:
        data[test_size] = collect_effectiveness_stats(2, experiment_dir, str(test_size), formulas=['ochiai'])['ochiai']
    # Reformat data
    models = MODELS + list(REAL_FAULTS.keys())
    avg_effectiveness_list = [[np.average(data[test_size][model]) for test_size in test_sizes] for model in models]
    # Generate plot for mutant fault
    generate_multiple_lines_plot(models[:8], test_sizes, 'Test Suite Size (%)', avg_effectiveness_list[:8],
                                 'Avg % AST nodes not needing inspection', (9, 5),
                                 effectiveness_plot_path + '-mutant.eps')
    # Generate plot for real fault
    generate_multiple_lines_plot(models[8:], test_sizes, 'Test Suite Size (%)', avg_effectiveness_list[8:],
                                 'Avg % AST nodes not needing inspection', (9, 5),
                                 effectiveness_plot_path + '-real.eps')


def generate_effectiveness_vs_test_generation_techniques_plot(experiment_dir, effectiveness_plot_path):
    """
    Generate effectiveness plot for both mutation-based tests and manually generated tests.
    :param experiment_dir:
    :param effectiveness_plot_path:
    :return:
    """
    test_info = OrderedDict([('mutation-based', '100'), ('manual', 'm100')])
    data = OrderedDict()
    for test_type in test_info.keys():
        data[test_type] = \
        collect_effectiveness_stats(2, experiment_dir, test_info[test_type], formulas=['ochiai'], models=[])['ochiai']
    generate_effectiveness_dot_plot('Avg % AST nodes not needing inspection', data, (9, 5), effectiveness_plot_path)


def generate_time_performance_table(experiment_dir, time_performance_number_path, time_performance_table_path):
    """
    Generate time performance table across models with 100% test suite using Ochiai formula.
    :param experiment_dir:
    :param time_performance_number_path:
    :param time_performance_table_path:
    :return:
    """
    data = collect_time_stats(2, experiment_dir, '100', ['ochiai'])['ochiai']
    stats = ''
    content = '\\begin{tabular}{' + '|r' * 6 + '|}\n'
    content += '\hline\n'
    content += '\TModel & \TMinValue & \TMaxValue & \TMedianValue & \TAvgValue & \TStdValue \\\\ \hline\n'
    for model_name, values in data.items():
        min_value = min(values)
        max_value = max(values)
        median_value = np.median(values)
        avg_value = np.average(values)
        std_value = np.std(values)
        stats += '\DefMacro{' + model_name + '_Time_Min}{' + '{0:.2f}'.format(min_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Time_Max}{' + '{0:.2f}'.format(max_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Time_Median}{' + '{0:.2f}'.format(median_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Time_Avg}{' + '{0:.2f}'.format(avg_value) + '}\n'
        stats += '\DefMacro{' + model_name + '_Time_Std}{' + '{0:.2f}'.format(std_value) + '}\n'
        if model_name == 'farmerFaulty':
            content += '\hline\n'
        content += '\UseMacro{' + model_name + '} & \UseMacro{' + model_name + '_Time_Min} & \UseMacro{' + model_name + '_Time_Max} & \UseMacro{' + model_name + '_Time_Median} & \UseMacro{' + model_name + '_Time_Avg} & \UseMacro{' + model_name + '_Time_Std} \\\\ \hline\n'
    content += '\end{tabular}'
    write(stats, time_performance_number_path)
    write(content, time_performance_table_path)


def generate_formula_effectiveness_boxplot(order_number, experiment_dir, formula_effectiveness_boxplot_path):
    """
    Generate boxplots for effectiveness across models with different formulas.
    :param order_number:
    :param experiment_dir:
    :param formula_effectiveness_boxplot_path:
    :return:
    """
    data = collect_effectiveness_stats(order_number, experiment_dir, '100')
    ddata = []
    for formula, val in data.iteritems():
        d = []
        for model, scores in val.iteritems():
            d.append(scores)
        ddata.append(d)
    generate_grouped_boxplot(ddata, '% AST nodes not needing inspection', (9, 5), formula_effectiveness_boxplot_path)


def compute_order(order_number):
    if order_number == 0:
        return 'real'
    if order_number == 1:
        return '1st'
    if order_number == 2:
        return '2nd'
    return '%dth' % order_number


def collect_effectiveness_stats(order_number, experiment_dir, test_size, formulas=FORMULAS, models=MODELS):
    def process_file(eff_info_path, lst):
        # Ignore unfinished experiments which throw IOError because eff.info does not exist.
        try:
            with open(eff_info_path) as f:
                for line in f:
                    matcher = re.match('Explored: (\\d+), Total: (\\d+)', line)
                    if matcher:
                        explored = int(matcher.group(1))
                        total = int(matcher.group(2))
                        lst.append((1 - explored * 1.0 / total) * 100)
        except IOError as e:
            print e

    data = OrderedDict()
    for formula in formulas:
        data[formula] = OrderedDict()
        for model in models:
            data[formula][model] = list()
            eff_info_path = os.path.join(experiment_dir, 'meta', compute_order(order_number), model, formula, test_size,
                                         'eff.info')
            process_file(eff_info_path, data[formula][model])
    for formula in formulas:
        for model, faulty_models in REAL_FAULTS.iteritems():
            data[formula][model] = list()
            for faulty_model in faulty_models:
                eff_info_path = os.path.join(experiment_dir, 'meta', compute_order(0), faulty_model, formula, test_size,
                                             'eff.info')
                process_file(eff_info_path, data[formula][model])
    return data


def collect_time_stats(order_number, experiment_dir, test_size, formulas=FORMULAS):
    def process_file(time_info_path, lst):
        try:
            with open(time_info_path) as f:
                find_time = False
                for line in f:
                    matcher = re.match('real\\s+(.*)m(.*)s', line)
                    if matcher:
                        lst.append(float(matcher.group(1)) * 60 + float(matcher.group(2)))
                        find_time = True
                        break
                if not find_time:
                    print time_info_path + ' does not contain real time.'
        except IOError as e:
            print e

    data = OrderedDict()
    for formula in formulas:
        data[formula] = OrderedDict()
        for model in MODELS:
            data[formula][model] = list()
            time_result_dir = os.path.join(experiment_dir, 'meta', compute_order(order_number), model, formula,
                                           test_size)
            time_files = glob(time_result_dir + '/*.time')
            for time_file in time_files:
                process_file(time_file, data[formula][model])
    for formula in formulas:
        for model, faulty_models in REAL_FAULTS.iteritems():
            data[formula][model] = list()
            for faulty_model in faulty_models:
                time_result_dir = os.path.join(experiment_dir, 'meta', compute_order(0), faulty_model, formula,
                                               test_size)
                time_files = glob(time_result_dir + '/*.time')
                for time_file in time_files:
                    process_file(time_file, data[formula][model])
    return data


def main():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    experiment_dir = os.path.join(current_dir, '../experiments')
    paper_dir = os.path.join(current_dir, '../paper/icst18')
    generate_models_info_table(os.path.join(paper_dir, 'tables/models-info-table.tex'))
    generate_effectiveness_table(2, experiment_dir, os.path.join(paper_dir, 'numbers/effectiveness-stats.tex'),
                                 os.path.join(paper_dir, 'tables/effectiveness-stats-table.tex'))
    generate_effectiveness_vs_test_suite_size_plot(experiment_dir,
                                                   os.path.join(paper_dir, 'figures/effectiveness-vs-test-sizes'))
    generate_effectiveness_vs_test_generation_techniques_plot(experiment_dir, os.path.join(paper_dir,
                                                                                           'figures/effectiveness-vs-test-type.eps'))
    generate_time_performance_table(experiment_dir, os.path.join(paper_dir, 'numbers/time-overhead.tex'),
                                    os.path.join(paper_dir, 'tables/time-overhead-table.tex'))
    generate_formula_effectiveness_boxplot(2, experiment_dir,
                                           os.path.join(paper_dir, 'figures/formula-effectiveness.eps'))


if __name__ == '__main__':
    main()
