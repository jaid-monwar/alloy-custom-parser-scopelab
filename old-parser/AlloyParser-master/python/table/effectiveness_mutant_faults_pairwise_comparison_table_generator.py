from common import *

PAIRWISE_MACRO_TEMPLATE = 'effectiveness-mutant-fault-pairwise-win-{}-{}-{}'


def collect_data(model_name, meta_dir):
    data = OrderedDict([
        (COVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (UNSAT_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (SAT_UNSAT_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (MUTATION_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (HYBRID_AVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    for technique in TECHNIQUES:
        # Collect CoverageFL, UnsatFL, SatUnsatFL, MutationFL and HybridFL effectiveness.
        effectiveness_info = get_mutant_fault_meta_path(meta_dir, model_name, technique, 'ochiai', 0.7,
                                                        EFFECTIVENESS_INFO_FILE)
        with open(effectiveness_info, 'r+') as f:
            for line in f:
                # First collect distance metrics.
                for metric, pattern in DISTANCE_METRICS.iteritems():
                    if metric not in data[technique][DISTANCE]:
                        data[technique][DISTANCE][metric] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                        # value = float(num_of_explored_nodes) / int(num_of_total_nodes)
                        value = int(num_of_explored_nodes)
                        data[technique][DISTANCE][metric].append(value)
                        # One line can only match to one metric.
                        break
                # Then collect count metrics
                for metric, pattern in COUNT_METRICS.iteritems():
                    if metric not in data[technique][COUNT]:
                        data[technique][COUNT][metric] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                        data[technique][COUNT][metric].append(int(num_of_faulty_nodes))
                        # One line can only match to one metric.
                        break
    return data


def merge_data_and_generate_macros(overview_absolute_data, number_path):
    avg_absolute_data = OrderedDict([
        (COVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (UNSAT_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (SAT_UNSAT_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (MUTATION_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (HYBRID_AVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    for model_name in MODEL_NAME_MAPPING:
        for technique in TECHNIQUES:
            for metric_name in DISTANCE_METRICS:
                if metric_name not in avg_absolute_data[technique][DISTANCE]:
                    avg_absolute_data[technique][DISTANCE][metric_name] = list()
                avg_absolute_data[technique][DISTANCE][metric_name].append(
                    avg(overview_absolute_data[model_name][technique][DISTANCE][metric_name]))
            for metric_name in COUNT_METRICS:
                if metric_name not in avg_absolute_data[technique][COUNT]:
                    avg_absolute_data[technique][COUNT][metric_name] = list()
                avg_absolute_data[technique][COUNT][metric_name].append(
                    avg(overview_absolute_data[model_name][technique][COUNT][metric_name]))
    # Compute pairwise wins.
    content = ''
    for metric_name in DISTANCE_METRICS:
        pairwise_wins = defaultdict(int)
        for i in range(len(MODEL_NAME_MAPPING)):
            for from_technique in TECHNIQUES:
                for to_technique in TECHNIQUES:
                    from_distance = avg_absolute_data[from_technique][DISTANCE][metric_name][i]
                    to_distance = avg_absolute_data[to_technique][DISTANCE][metric_name][i]
                    # The smaller the better.
                    if from_distance < to_distance:
                        pairwise_wins[(from_technique, to_technique)] += 1
        for from_technique in TECHNIQUES:
            for to_technique in TECHNIQUES:
                value = '='
                if pairwise_wins[(from_technique, to_technique)] > pairwise_wins[(to_technique, from_technique)]:
                    value = '>'
                elif pairwise_wins[(from_technique, to_technique)] < pairwise_wins[(to_technique, from_technique)]:
                    value = '<'
                content += define_macro(PAIRWISE_MACRO_TEMPLATE.format(from_technique, to_technique, metric_name),
                                        value)
                # content += define_macro(
                #     PAIRWISE_MACRO_TEMPLATE.format(from_technique, to_technique, metric_name),
                #     format_float(pairwise_wins[(from_technique, to_technique)])) + '\n'
    for metric_name in COUNT_METRICS:
        pairwise_wins = defaultdict(int)
        for i in range(len(MODEL_NAME_MAPPING)):
            for from_technique in TECHNIQUES:
                for to_technique in TECHNIQUES:
                    from_distance = avg_absolute_data[from_technique][COUNT][metric_name][i]
                    to_distance = avg_absolute_data[to_technique][COUNT][metric_name][i]
                    # The bigger the better.
                    if from_distance > to_distance:
                        pairwise_wins[(from_technique, to_technique)] += 1
        for from_technique in TECHNIQUES:
            for to_technique in TECHNIQUES:
                value = '='
                if pairwise_wins[(from_technique, to_technique)] > pairwise_wins[(to_technique, from_technique)]:
                    value = '>'
                elif pairwise_wins[(from_technique, to_technique)] < pairwise_wins[(to_technique, from_technique)]:
                    value = '<'
                content += define_macro(PAIRWISE_MACRO_TEMPLATE.format(from_technique, to_technique, metric_name),
                                        value)
                # content += define_macro(
                #     PAIRWISE_MACRO_TEMPLATE.format(from_technique, to_technique, metric_name),
                #     format_float(pairwise_wins[(from_technique, to_technique)])) + '\n'
    write(content, number_path)


def generate_table(metric_names, table_path):
    technique_size = len(TECHNIQUES)
    column_num = len(metric_names) * technique_size + 1
    content = '\\begin{tabular}{' + '|r' * column_num + '|}\n'
    content += '\hline\n'
    content += '\multirow{2}{*}{\TTechnique} & ' + ' & '.join(
        ['\multicolumn{' + str(technique_size) + '}{c|}{' + use_macro(metric_name) + '}' for metric_name in
         metric_names]) + ' \\\\ \cline{2-' + str(column_num) + '}\n'
    content += (' & ' + ' & '.join(
        [use_macro(technique) for technique in TECHNIQUES])) * len(metric_names) + ' \\\\ \hline\n'
    for from_technique in TECHNIQUES:
        content += use_macro(from_technique)
        for metric_name in metric_names:
            for to_technique in TECHNIQUES:
                content += ' & {}'.format(
                    use_macro(PAIRWISE_MACRO_TEMPLATE.format(from_technique, to_technique, metric_name)))
        content += ' \\\\ \hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    number_path = path.join(PAPER_DIR, 'numbers', 'effectiveness-mutant-fault-pairwise-number.tex')
    overview_data = OrderedDict()
    for model_name in MODEL_NAME_MAPPING:
        overview_data[model_name] = collect_data(model_name, meta_dir)
    merge_data_and_generate_macros(overview_data, number_path)
    generate_table(DISTANCE_METRICS,
                   path.join(PAPER_DIR, 'tables', 'effectiveness-mutant-fault-pairwise-distance-metrics-table.tex'))
    generate_table(COUNT_METRICS,
                   path.join(PAPER_DIR, 'tables', 'effectiveness-mutant-fault-pairwise-count-metrics-table.tex'))


if __name__ == '__main__':
    main()
