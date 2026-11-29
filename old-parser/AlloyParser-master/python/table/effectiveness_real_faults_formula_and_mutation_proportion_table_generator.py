from common import *

DEFAULT_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-{}-{}-{}-{}'
DEFAULT_AVG_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-avg-{}-{}-{}-{}'
DEFAULT_MED_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-med-{}-{}-{}-{}'
DEFAULT_STD_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-std-{}-{}-{}-{}'
DEFAULT_SUM_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-sum-{}-{}-{}-{}'
DEFAULT_WIN_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-win--{}{}-{}-{}'
ABSOLUTE_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-absolute-{}-{}-{}-{}'
ABSOLUTE_AVG_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-absolute-avg-{}-{}-{}-{}'
ABSOLUTE_MED_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-absolute-med-{}-{}-{}-{}'
ABSOLUTE_STD_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-absolute-std-{}-{}-{}-{}'
ABSOLUTE_SUM_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-absolute-sum-{}-{}-{}-{}'
ABSOLUTE_WIN_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-absolute-win-{}-{}-{}-{}'
ABSOLUTE_VALUE = 'absolute'
PERCENTAGE = 'percentage'
OVERALL_AVG_MACRO_TEMPLATE = 'effectiveness-real-fault-formula-mutationfl-proportion-overall-avg-{}-{}-{}'


def collect_data_and_generate_macros(meta_dir, number_path):
    data = OrderedDict()
    absolute_data = OrderedDict()
    for formula in FORMULAS:
        for proportion in MUTATION_FL_PROPORTIONS:
            data[(formula, proportion)] = OrderedDict([
                (DISTANCE, OrderedDict()),
                (COUNT, OrderedDict())
            ])
            absolute_data[(formula, proportion)] = OrderedDict([
                (DISTANCE, OrderedDict()),
                (COUNT, OrderedDict())
            ])
    content = ''
    for faulty_model_name in REAL_FAULTS_INFO:
        for formula in FORMULAS:
            for proportion in MUTATION_FL_PROPORTIONS:
                # Collect effectiveness for 0.1, 0.2, ... 1.0 threshold in HybridFL.
                effectiveness_info = get_real_fault_meta_path(meta_dir, faulty_model_name, HYBRID_AVERAGE_FL, formula,
                                                              None, proportion, EFFECTIVENESS_INFO_FILE)
                with open(effectiveness_info, 'r+') as f:
                    for line in f:
                        # First collect distance metrics.
                        for metric_name, pattern in DISTANCE_METRICS.iteritems():
                            if metric_name not in data[(formula, proportion)][DISTANCE]:
                                data[(formula, proportion)][DISTANCE][metric_name] = list()
                            if metric_name not in absolute_data[(formula, proportion)][DISTANCE]:
                                absolute_data[(formula, proportion)][DISTANCE][metric_name] = list()
                            matcher = re.match(pattern, line)
                            if matcher:
                                found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                                value = float(num_of_explored_nodes) / int(num_of_total_nodes)
                                data[(formula, proportion)][DISTANCE][metric_name].append(value)
                                # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                                #                         format_float(value)) + '\n'
                                value = int(num_of_explored_nodes)
                                absolute_data[(formula, proportion)][DISTANCE][metric_name].append(value)
                                # content += define_macro(ABSOLUTE_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                                #                         format_float(value)) + '\n'
                                # One line can only match to one metric.
                                break
                        # Then collect count metrics
                        for metric_name, pattern in COUNT_METRICS.iteritems():
                            if metric_name not in data[(formula, proportion)][COUNT]:
                                data[(formula, proportion)][COUNT][metric_name] = list()
                            if metric_name not in absolute_data[(formula, proportion)][COUNT]:
                                absolute_data[(formula, proportion)][COUNT][metric_name] = list()
                            matcher = re.match(pattern, line)
                            if matcher:
                                found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                                value = int(num_of_faulty_nodes)
                                data[(formula, proportion)][COUNT][metric_name].append(value)
                                # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                                #                         format_float(value)) + '\n'
                                absolute_data[(formula, proportion)][COUNT][metric_name].append(value)
                                # One line can only match to one metric.
                                break
    # Compute averages, median and std.
    for formula in FORMULAS:
        for proportion in MUTATION_FL_PROPORTIONS:
            for metric_name in DISTANCE_METRICS:
                content += define_macro(
                    DEFAULT_AVG_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(avg(data[(formula, proportion)][DISTANCE][metric_name]))) + '\n'
                content += define_macro(
                    ABSOLUTE_AVG_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(avg(absolute_data[(formula, proportion)][DISTANCE][metric_name]))) + '\n'
                content += define_macro(
                    DEFAULT_MED_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(np.median(data[(formula, proportion)][DISTANCE][metric_name]))) + '\n'
                content += define_macro(
                    ABSOLUTE_MED_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(
                        np.median(absolute_data[(formula, proportion)][DISTANCE][metric_name]))) + '\n'
                content += define_macro(
                    DEFAULT_STD_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(np.std(data[(formula, proportion)][DISTANCE][metric_name]))) + '\n'
                content += define_macro(
                    ABSOLUTE_STD_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(np.std(absolute_data[(formula, proportion)][DISTANCE][metric_name]))) + '\n'
            for metric_name in COUNT_METRICS:
                content += define_macro(
                    ABSOLUTE_AVG_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(avg(absolute_data[(formula, proportion)][COUNT][metric_name]))) + '\n'
                content += define_macro(
                    ABSOLUTE_SUM_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(sum(absolute_data[(formula, proportion)][COUNT][metric_name]))) + '\n'
                content += define_macro(
                    DEFAULT_SUM_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, formula, proportion, metric_name),
                    format_float(sum(data[(formula, proportion)][COUNT][metric_name]))) + '\n'
    write(content, number_path)
    return data, absolute_data


def generate_table(technique, metric_name, table_path):
    def metric_value(_technique, _formula, _proportion):
        if 'top' in metric_name:
            return use_macro(ABSOLUTE_SUM_MACRO_TEMPLATE.format(_technique, _formula, _proportion, metric_name))
        return use_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(_technique, _formula, _proportion, metric_name))
    content = '\\begin{tabular}{' + '|r' * (len(MUTATION_FL_PROPORTIONS) + 1) + '|}\n'
    content += '\hline\n'
    content += '\TFormula & ' + ' & '.join(MUTATION_FL_PROPORTIONS) + ' \\\\ \hline\n'
    for formula in FORMULAS:
        content += use_macro(formula) + ' & ' + ' & '.join(
            [metric_value(technique, formula, proportion) for proportion in MUTATION_FL_PROPORTIONS]) + ' \\\\ \hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    number_path = path.join(PAPER_DIR, 'numbers',
                            'effectiveness-real-faults-formula-mutationfl-proportion-{}-number.tex'.format(
                                HYBRID_AVERAGE_FL))
    collect_data_and_generate_macros(meta_dir, number_path)
    for metric_name in METRICS_NAME_MAPPING:
        table_path = path.join(PAPER_DIR, 'tables',
                               'effectiveness-real-faults-formula-mutationfl-proportion-{}-{}-table.tex'.format(
                                   HYBRID_AVERAGE_FL, metric_name))
        generate_table(HYBRID_AVERAGE_FL, metric_name, table_path)


if __name__ == '__main__':
    main()
