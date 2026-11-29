from common import *

DEFAULT_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-{}-{}-{}'
DEFAULT_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-avg-{}-{}-{}'
DEFAULT_MED_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-med-{}-{}-{}'
DEFAULT_STD_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-std-{}-{}-{}'
DEFAULT_SUM_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-sum-{}-{}-{}'
DEFAULT_WIN_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-win-{}-{}-{}'
ABSOLUTE_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-{}-{}-{}'
ABSOLUTE_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-avg-{}-{}-{}'
ABSOLUTE_MED_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-med-{}-{}-{}'
ABSOLUTE_STD_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-std-{}-{}-{}'
ABSOLUTE_SUM_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-sum-{}-{}-{}'
ABSOLUTE_WIN_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-win-{}-{}-{}'
ABSOLUTE_VALUE = 'absolute'
PERCENTAGE = 'percentage'
OVERALL_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-overall-avg-{}-{}'
ABSOLUTE_AVG_BOLD_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-avg-bold-{}-{}-{}'
ABSOLUTE_AVG_OF_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-avg-of-avg-{}-{}'
ABSOLUTE_MED_OF_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-med-of-avg-{}-{}'
ABSOLUTE_STD_OF_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-std-of-avg-{}-{}'
ABSOLUTE_SUM_OF_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-sum-of-avg-{}-{}'
ABSOLUTE_WIN_OF_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-metric-absolute-win-of-avg-{}-{}'


def collect_data_and_generate_macros(model_name, meta_dir, number_path):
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
        (HYBRID_THRESHOLD_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (HYBRID_AVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    absolute_data = OrderedDict([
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
        (HYBRID_THRESHOLD_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (HYBRID_AVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    content = ''
    for technique in TECHNIQUES:
        # Collect CoverageFL, UnsatFL, SatUnsatFL, MutationFL and HybridFL effectiveness.
        effectiveness_info = get_mutant_fault_meta_path(meta_dir, model_name, technique, OCHIAI, 0.7,
                                                        EFFECTIVENESS_INFO_FILE)
        with open(effectiveness_info, 'r+') as f:
            for line in f:
                # First collect distance metrics.
                for metric_name, pattern in DISTANCE_METRICS.iteritems():
                    if metric_name not in data[technique][DISTANCE]:
                        data[technique][DISTANCE][metric_name] = list()
                    if metric_name not in absolute_data[technique][DISTANCE]:
                        absolute_data[technique][DISTANCE][metric_name] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                        value = float(num_of_explored_nodes) / int(num_of_total_nodes)
                        data[technique][DISTANCE][metric_name].append(value)
                        # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        value = int(num_of_explored_nodes)
                        absolute_data[technique][DISTANCE][metric_name].append(value)
                        # content += define_macro(ABSOLUTE_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        # One line can only match to one metric.
                        break
                # Then collect count metrics
                for metric_name, pattern in COUNT_METRICS.iteritems():
                    if metric_name not in data[technique][COUNT]:
                        data[technique][COUNT][metric_name] = list()
                    if metric_name not in absolute_data[technique][COUNT]:
                        absolute_data[technique][COUNT][metric_name] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                        value = int(num_of_faulty_nodes)
                        data[technique][COUNT][metric_name].append(value)
                        # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        absolute_data[technique][COUNT][metric_name].append(value)
                        # One line can only match to one metric.
                        break
    # Compute averages, median and std.
    for technique in TECHNIQUES:
        for metric_name in DISTANCE_METRICS:
            content += define_macro(DEFAULT_AVG_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(avg(data[technique][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(avg(absolute_data[technique][DISTANCE][metric_name]))) + '\n'
            content += define_macro(DEFAULT_MED_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(np.median(data[technique][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_MED_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(np.median(absolute_data[technique][DISTANCE][metric_name]))) + '\n'
            content += define_macro(DEFAULT_STD_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(np.std(data[technique][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_STD_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(np.std(absolute_data[technique][DISTANCE][metric_name]))) + '\n'
        for metric_name in COUNT_METRICS:
            content += define_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(avg(absolute_data[technique][COUNT][metric_name]))) + '\n'
            content += define_macro(DEFAULT_SUM_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                    format_float(sum(data[technique][COUNT][metric_name]))) + '\n'
    write(content, number_path)
    return data, absolute_data


def generate_violin_plot(data, figure_path, figure_size):
    def set_violin_color(vp, color):
        for pc in vp['bodies']:
            pc.set_facecolor(color)
            pc.set_edgecolor('#969696')
            pc.set_alpha(1)
        vp['cbars'].set_alpha(0)
        vp['cmins'].set_edgecolor('#969696')
        vp['cmaxes'].set_edgecolor('#969696')
        vp['cmeans'].set_edgecolor(mean_color)
        vp['cmeans'].set_linewidth(2)
        vp['cmedians'].set_edgecolor(median_color)
        vp['cmedians'].set_linewidth(2)

    font_size = 14
    colors = [HEX_COLORS[color] for color in [MAGENTA, RED, BLUE, YELLOW, GREEN]]
    delta = 0.3
    width = 0.35
    group_size = len(TECHNIQUES)
    deltas = [i * delta for i in range(-(group_size - 1), group_size, 2)]
    # Coverage based, Unsat based, Hitbased, and AlloyFL
    group_data = [data[technique][DISTANCE].values() for technique in TECHNIQUES]
    distance_metrics_len = len(DISTANCE_METRICS)
    count_metrics_len = len(COUNT_METRICS)
    metrics_len = distance_metrics_len + count_metrics_len
    fig = plt.figure(figsize=figure_size, dpi=100)
    ax1 = fig.add_subplot(111)
    ax2 = ax1.twinx()

    violin_plots = []
    # Draw distance metrics.
    for i in range(group_size):
        vp = ax1.violinplot(group_data[i],
                            positions=np.array(xrange(distance_metrics_len)) * group_size + deltas[i],
                            widths=width, showmedians=True, showmeans=True)
        set_violin_color(vp, colors[i])
        violin_plots.append(vp)
    ax1.margins(0.02)

    group_data = [data[technique][COUNT].values() for technique in TECHNIQUES]
    max_ax2_y_value = 0
    # Draw count metrics.
    for i in range(group_size):
        max_ax2_y_value = max(max_ax2_y_value, max(reduce(lambda x, y: x + y, group_data[i])))
        vp = ax2.violinplot(group_data[i],
                            positions=np.array(xrange(distance_metrics_len, metrics_len)) * group_size + deltas[i],
                            widths=width, showmedians=True, showmeans=True)
        set_violin_color(vp, colors[i])
        violin_plots.append(vp)
    ax2.margins(0.02)
    ax1.axvline(x=(distance_metrics_len - 0.5) * group_size, linestyle='dashed', linewidth=1, color="#1f77b4")
    # handles = []
    # for i in range(technique_size):
    #     handles.append(mpatches.Patch(color=colors[i], label=[BASELINE, ALLOYFL][i]))
    # plt.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.15), fancybox=True,
    #            ncol=technique_size)
    metrics_name = METRICS_NAME_MAPPING.values()
    ax1.set_xticks(np.arange(0, metrics_len * group_size, group_size))
    ax1.set_xticklabels(metrics_name, rotation=15, ha='right')
    ax1.set_xlim(-(group_size - 1) * delta - width - 0.1,
                 (metrics_len - 1) * group_size + (group_size - 1) * delta + width + 0.1)
    ax1_yrange = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    ax1.set_yticks(ax1_yrange)
    ax1.set_yticklabels([str(e) for e in ax1_yrange])
    ax1.set_ylabel('Distance Metrics', fontsize=font_size)
    ax2.set_ylabel('TopK Metrics', fontsize=font_size)
    extra_lim = 0.02
    ax1.set_ylim(-extra_lim, 1 + extra_lim)
    max_ax2_y_value = max(int(ceil(max_ax2_y_value)), 1)
    ax2_yrange = range(0, max_ax2_y_value + 1, 1)
    ax2.set_yticks(ax2_yrange)
    ax2.set_yticklabels([str(e) for e in ax2_yrange])
    ax2.set_ylim(-extra_lim * max_ax2_y_value, (1 + extra_lim) * max_ax2_y_value)
    head_width = 0.1
    head_length = 0.075 * max_ax2_y_value
    arrow_length = 0.1 * max_ax2_y_value
    arrow1 = plt.arrow((distance_metrics_len - 0.5) * group_size - delta, max_ax2_y_value, 0.0, -arrow_length,
                       fc=arrow_color, ec=arrow_color, head_width=head_width, head_length=head_length)
    plt.arrow((distance_metrics_len - 0.5) * group_size + delta, max_ax2_y_value - arrow_length - head_length, 0.0,
              arrow_length, fc=arrow_color, ec=arrow_color, head_width=head_width, head_length=head_length)
    ax1.legend([violin_plots[i]['bodies'][0] for i in range(group_size)] + [mean_line, median_line] + [arrow1],
               TECHNIQUE_NAME_MAPPING.values() + ['mean', 'median'] + ['better'],
               loc='upper center', bbox_to_anchor=(0.5, -0.1), fancybox=True, ncol=group_size + 3,
               handler_map={mpatches.FancyArrow: HandlerPatch(patch_func=make_legend_arrow)})
    plt.tight_layout()
    plt.savefig(figure_path, dpi=400, bbox_inches='tight', pad_inches=0.1)


def merge_data_and_generate_macros(overview_data, overview_absolute_data, number_path):
    absolute_data = OrderedDict([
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
        (HYBRID_THRESHOLD_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (HYBRID_AVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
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
        (HYBRID_THRESHOLD_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (HYBRID_AVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    avg_data = OrderedDict([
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
        (HYBRID_THRESHOLD_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (HYBRID_AVERAGE_FL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    optimum_dic = dict()
    content = ''
    for model_name in MODEL_NAME_MAPPING:
        for technique in TECHNIQUES:
            for metric_name in DISTANCE_METRICS:
                if metric_name not in absolute_data[technique][DISTANCE]:
                    absolute_data[technique][DISTANCE][metric_name] = list()
                absolute_data[technique][DISTANCE][metric_name] += overview_absolute_data[model_name][technique][DISTANCE][
                    metric_name]
                if metric_name not in avg_absolute_data[technique][DISTANCE]:
                    avg_absolute_data[technique][DISTANCE][metric_name] = list()
                avg_absolute_data[technique][DISTANCE][metric_name].append(
                    avg(overview_absolute_data[model_name][technique][DISTANCE][metric_name]))
                if metric_name not in avg_data[technique][DISTANCE]:
                    avg_data[technique][DISTANCE][metric_name] = list()
                avg_data[technique][DISTANCE][metric_name].append(
                    avg(overview_data[model_name][technique][DISTANCE][metric_name]))
            for metric_name in COUNT_METRICS:
                if metric_name not in absolute_data[technique][COUNT]:
                    absolute_data[technique][COUNT][metric_name] = list()
                absolute_data[technique][COUNT][metric_name] += overview_absolute_data[model_name][technique][COUNT][metric_name]
                if metric_name not in avg_absolute_data[technique][COUNT]:
                    avg_absolute_data[technique][COUNT][metric_name] = list()
                avg_absolute_data[technique][COUNT][metric_name].append(
                    avg(overview_absolute_data[model_name][technique][COUNT][metric_name]))
                if metric_name not in avg_data[technique][COUNT]:
                    avg_data[technique][COUNT][metric_name] = list()
                avg_data[technique][COUNT][metric_name].append(
                    avg(overview_data[model_name][technique][COUNT][metric_name]))
    # Compute overall average.
    for metric_name in DISTANCE_METRICS:
        for technique in TECHNIQUES:
            content += define_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    format_float(avg(absolute_data[technique][DISTANCE][metric_name]))) + '\n'
    for metric_name in COUNT_METRICS:
        for technique in TECHNIQUES:
            content += define_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    format_float(avg(absolute_data[technique][COUNT][metric_name]))) + '\n'
    # Compute average of averages of 18 models.
    # Compute wins.
    for metric_name in DISTANCE_METRICS:
        absolute_win_num = OrderedDict([(technique, 0) for technique in TECHNIQUES])
        for i in range(len(MODEL_NAME_MAPPING)):
            model_name = MODEL_NAME_MAPPING.keys()[i]
            distances = [avg_absolute_data[technique][DISTANCE][metric_name][i] for technique in TECHNIQUES]
            min_distance = min(distances)
            for technique in TECHNIQUES:
                value = format_float(avg_absolute_data[technique][DISTANCE][metric_name][i])
                if avg_absolute_data[technique][DISTANCE][metric_name][i] == min_distance:
                    absolute_win_num[technique] += 1
                    optimum_dic[(model_name, metric_name, technique)] = value
                    # value = bold(value)
                content += define_macro(ABSOLUTE_AVG_BOLD_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                        value) + '\n'
        for technique in TECHNIQUES:
            content += define_macro(ABSOLUTE_WIN_OF_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    str(absolute_win_num[technique])) + '\n'
        best_techniques = get_optimal_keys(absolute_win_num, max)
        for best_technique in best_techniques:
            optimum_dic[(WIN, metric_name, best_technique)] = absolute_win_num[best_technique]
    for metric_name in COUNT_METRICS:
        absolute_win_num = OrderedDict([(technique, 0) for technique in TECHNIQUES])
        for i in range(len(MODEL_NAME_MAPPING)):
            model_name = MODEL_NAME_MAPPING.keys()[i]
            distances = [avg_absolute_data[technique][COUNT][metric_name][i] for technique in TECHNIQUES]
            min_distance = max(distances)
            for technique in TECHNIQUES:
                value = format_float(avg_absolute_data[technique][COUNT][metric_name][i])
                if 0 < min_distance == avg_absolute_data[technique][COUNT][metric_name][i]:
                    absolute_win_num[technique] += 1
                    optimum_dic[(model_name, metric_name, technique)] = value
                    # value = bold(value)
                content += define_macro(ABSOLUTE_AVG_BOLD_MACRO_TEMPLATE.format(technique, model_name, metric_name),
                                        value) + '\n'
        for technique in TECHNIQUES:
            content += define_macro(ABSOLUTE_WIN_OF_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    str(absolute_win_num[technique])) + '\n'
        best_techniques = get_optimal_keys(absolute_win_num, max)
        for best_technique in best_techniques:
            optimum_dic[(WIN, metric_name, best_technique)] = absolute_win_num[best_technique]
    # Compute averages, median and std.
    best_dic = defaultdict(list)
    for metric_name in DISTANCE_METRICS:
        for technique in TECHNIQUES:
            avg_metric = avg(avg_absolute_data[technique][DISTANCE][metric_name])
            content += define_macro(ABSOLUTE_AVG_OF_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    format_float(avg_metric)) + '\n'
            best_dic[(AVG, metric_name, technique)].append(avg_metric)

            med_metric = np.median(avg_absolute_data[technique][DISTANCE][metric_name])
            content += define_macro(ABSOLUTE_MED_OF_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    format_float(med_metric)) + '\n'
            best_dic[(MED, metric_name, technique)].append(med_metric)

            std_metric = np.std(avg_absolute_data[technique][DISTANCE][metric_name])
            content += define_macro(ABSOLUTE_STD_OF_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    format_float(std_metric)) + '\n'
            best_dic[(STD, metric_name, technique)].append(std_metric)
        avg_best_keys = get_best_techniques(best_dic, (AVG, metric_name), min)
        for avg_best_key in avg_best_keys:
            optimum_dic[avg_best_key] = best_dic[avg_best_key]
        med_best_keys = get_best_techniques(best_dic, (MED, metric_name), min)
        for med_best_key in med_best_keys:
            optimum_dic[med_best_key] = best_dic[med_best_key]
        std_best_keys = get_best_techniques(best_dic, (STD, metric_name), min)
        for std_best_key in std_best_keys:
            optimum_dic[std_best_key] = best_dic[std_best_key]
    for metric_name in COUNT_METRICS:
        for technique in TECHNIQUES:
            sum_metric = sum(avg_absolute_data[technique][COUNT][metric_name])
            content += define_macro(ABSOLUTE_SUM_OF_AVG_MACRO_TEMPLATE.format(technique, metric_name),
                                    format_float(sum_metric)) + '\n'
            best_dic[(SUM, metric_name, technique)].append(sum_metric)
        sum_best_keys = get_best_techniques(best_dic, (SUM, metric_name), max)
        for sum_best_key in sum_best_keys:
            optimum_dic[sum_best_key] = best_dic[sum_best_key]
    write(content, number_path)
    return avg_data, optimum_dic


def generate_overall_table(table_path):
    column_num = len(METRICS_NAME_MAPPING) + 1
    content = '\\begin{tabular}{' + '|r' * column_num + '|}\n'
    content += '\hline\n'
    content += '\TTechnique & ' + ' & '.join(
        [use_macro(metric_name) for metric_name in METRICS_NAME_MAPPING]) + ' \\\\ \hline\n'
    for technique in TECHNIQUES:
        content += use_macro(technique) + ' & ' + ' & '.join(
            [use_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, metric_name)) for metric_name in
             METRICS_NAME_MAPPING]) + ' \\\\ \hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def generate_avg_table(metric_names, table_path, optimum_dic, column_style=('r', 'r')):
    def compute_row(header, absolute_template, faulty_model_name=None, group_name=None):
        row = [header]
        for metric_name in metric_names:
            for technique in TECHNIQUES:
                if faulty_model_name:
                    value = '{}'.format(use_macro(
                        absolute_template.format(technique, faulty_model_name, metric_name)))
                else:
                    value = '{}'.format(use_macro(
                        absolute_template.format(technique, metric_name)))
                if (faulty_model_name, metric_name, technique) in optimum_dic:
                    value = bold(value)
                else:
                    if (group_name, metric_name, technique) in optimum_dic:
                        value = highlight(bold(value))
                row.append(value)
        return row

    first_column_style, normal_column_style = column_style
    technique_size = len(TECHNIQUES)

    content = '\\begin{tabular}{' + first_column_style + '|' + normal_column_style * technique_size + (
                '|' + normal_column_style * technique_size) * (len(metric_names) - 1) + '}\n'
    content += '\hline\n'
    row_body = []
    for metric_name in metric_names:
        bar = '|'
        if len(row_body) == len(metric_names) - 1:
            bar = ''
        row_body.append('\multicolumn{' + str(technique_size) + '}{c' + bar + '}{' + use_macro(metric_name) + '}')
    content += '\multirow{2}{*}{\TModel} & ' + ' & '.join(row_body) + ' \\\\\n'
    content += (' & ' + ' & '.join(
        [use_macro(technique) for technique in TECHNIQUES])) * len(metric_names) + ' \\\\ \hline\n'
    coloring = True
    for model_name in MODEL_NAME_MAPPING:
        color_content = '\\rowcolor{white}\n'
        if coloring:
            color_content = '\\rowcolor{Gray}\n'
        coloring = not coloring
        content += color_content + ' & '.join(
            compute_row(bold(use_macro(model_name)), ABSOLUTE_AVG_BOLD_MACRO_TEMPLATE, model_name, None)) + '\\\\\n'
    content += '\hline\hline\n'
    if metric_names == DISTANCE_METRICS:
        content += ' & '.join(
            compute_row('\TAvgValue', ABSOLUTE_AVG_OF_AVG_MACRO_TEMPLATE, None, AVG)) + '\\\\\n'
        content += ' & '.join(
            compute_row('\TMedianValue', ABSOLUTE_MED_OF_AVG_MACRO_TEMPLATE, None, MED)) + '\\\\\n'
        content += ' & '.join(
            compute_row('\TStdValue', ABSOLUTE_STD_OF_AVG_MACRO_TEMPLATE, None, STD)) + '\\\\\n'
    if metric_names == COUNT_METRICS:
        content += ' & '.join(
            compute_row('\TSumValue', ABSOLUTE_SUM_OF_AVG_MACRO_TEMPLATE, None, SUM)) + '\\\\\n'
    content += ' & '.join(
        compute_row('\TWin', ABSOLUTE_WIN_OF_AVG_MACRO_TEMPLATE, None, WIN)) + '\\\\ \hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    overview_data = OrderedDict()
    overview_absolute_data = OrderedDict()
    for model_name in MODEL_NAME_MAPPING:
        number_path = path.join(PAPER_DIR, 'numbers',
                                'effectiveness-mutant-faults-metrics-{}-number.tex'.format(model_name))
        data, absolute_data = collect_data_and_generate_macros(model_name, meta_dir, number_path)
        figure_path = path.join(PAPER_DIR, 'figures',
                                'effectiveness-mutant-faults-{}-violin-plot.eps'.format(model_name))
        generate_violin_plot(data, figure_path, (8, 5))
        overview_data[model_name] = data
        overview_absolute_data[model_name] = absolute_data
    number_path = path.join(PAPER_DIR, 'numbers', 'effectiveness-mutant-faults-metrics-overall-number.tex')
    avg_data, optimum_dic = merge_data_and_generate_macros(overview_data, overview_absolute_data, number_path)
    generate_violin_plot(avg_data, path.join(PAPER_DIR, 'figures', 'effectiveness-mutant-faults-avg-violin-plot.eps'),
                         (16, 4))
    generate_avg_table(DISTANCE_METRICS,
                       path.join(PAPER_DIR, 'tables', 'effectiveness-mutant-faults-avg-distance-metrics-table.tex'),
                       optimum_dic)
    generate_avg_table(COUNT_METRICS,
                       path.join(PAPER_DIR, 'tables', 'effectiveness-mutant-faults-avg-topk-metrics-table.tex'),
                       optimum_dic,
                       column_style=('R{1.1cm}', 'R{.65cm}'))
    table_path = path.join(PAPER_DIR, 'tables', 'effectiveness-mutant-faults-technique-all-table.tex')
    generate_overall_table(table_path)


if __name__ == '__main__':
    main()
