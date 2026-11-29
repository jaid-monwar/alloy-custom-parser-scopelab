from common import *

DEFAULT_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-{}-{}-{}'
DEFAULT_AVG_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-avg-{}-{}-{}'
DEFAULT_MED_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-med-{}-{}-{}'
DEFAULT_STD_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-std-{}-{}-{}'
DEFAULT_SUM_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-sum-{}-{}-{}'
DEFAULT_WIN_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-win-{}-{}-{}'
ABSOLUTE_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-absolute-{}-{}-{}'
ABSOLUTE_AVG_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-absolute-avg-{}-{}-{}'
ABSOLUTE_MED_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-absolute-med-{}-{}-{}'
ABSOLUTE_STD_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-absolute-std-{}-{}-{}'
ABSOLUTE_SUM_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-absolute-sum-{}-{}-{}'
ABSOLUTE_WIN_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-absolute-win-{}-{}-{}'
ABSOLUTE_VALUE = 'absolute'
PERCENTAGE = 'percentage'
OVERALL_AVG_MACRO_TEMPLATE = 'effectiveness-real-fault-test-ratio-overall-avg-{}-{}'


def collect_data_and_generate_macros(meta_dir, number_path):
    data = OrderedDict([
        (TEST_RATIO_10, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_20, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_30, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_40, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_50, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_60, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_70, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_80, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_90, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_100, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    absolute_data = OrderedDict([
        (TEST_RATIO_10, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_20, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_30, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_40, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_50, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_60, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_70, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_80, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_90, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (TEST_RATIO_100, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    optimum_dic = dict()
    content = ''
    for faulty_model_name in REAL_FAULTS_INFO:
        for test_ratio in TEST_RATIOS:
            for trial_id in range(1, TRIAL_NUMBER + 1):
                # Collect effectiveness for 0.1, 0.2, ... 1.0 threshold in HybridFL.
                if test_ratio == TEST_RATIO_100:
                    test_name = str(test_ratio)
                else:
                    test_name = '{}_{}'.format(test_ratio, trial_id)
                effectiveness_info = get_real_fault_meta_path_with_test_ratio(meta_dir, faulty_model_name,
                                                                              HYBRID_AVERAGE_FL, OCHIAI, None, 0.4,
                                                                              test_name, EFFECTIVENESS_INFO_FILE)
                with open(effectiveness_info, 'r+') as f:
                    for line in f:
                        # First collect distance metrics.
                        for metric_name, pattern in DISTANCE_METRICS.iteritems():
                            if metric_name not in data[test_ratio][DISTANCE]:
                                data[test_ratio][DISTANCE][metric_name] = OrderedDict()
                            if trial_id not in data[test_ratio][DISTANCE][metric_name]:
                                data[test_ratio][DISTANCE][metric_name][trial_id] = list()
                            if metric_name not in absolute_data[test_ratio][DISTANCE]:
                                absolute_data[test_ratio][DISTANCE][metric_name] = OrderedDict()
                            if trial_id not in absolute_data[test_ratio][DISTANCE][metric_name]:
                                absolute_data[test_ratio][DISTANCE][metric_name][trial_id] = list()
                            matcher = re.match(pattern, line)
                            if matcher:
                                found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                                value = float(num_of_explored_nodes) / int(num_of_total_nodes)
                                data[test_ratio][DISTANCE][metric_name][trial_id].append(value)
                                # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                                #                         format_float(value)) + '\n'
                                value = int(num_of_explored_nodes)
                                absolute_data[test_ratio][DISTANCE][metric_name][trial_id].append(value)
                                # content += define_macro(ABSOLUTE_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                                #                         format_float(value)) + '\n'
                                # One line can only match to one metric.
                                break
                        # Then collect count metrics
                        for metric_name, pattern in COUNT_METRICS.iteritems():
                            if metric_name not in data[test_ratio][COUNT]:
                                data[test_ratio][COUNT][metric_name] = OrderedDict()
                            if trial_id not in data[test_ratio][COUNT][metric_name]:
                                data[test_ratio][COUNT][metric_name][trial_id] = list()
                            if metric_name not in absolute_data[test_ratio][COUNT]:
                                absolute_data[test_ratio][COUNT][metric_name] = OrderedDict()
                            if trial_id not in absolute_data[test_ratio][COUNT][metric_name]:
                                absolute_data[test_ratio][COUNT][metric_name][trial_id] = list()
                            matcher = re.match(pattern, line)
                            if matcher:
                                found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                                value = int(num_of_faulty_nodes)
                                data[test_ratio][COUNT][metric_name][trial_id].append(value)
                                # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                                #                         format_float(value)) + '\n'
                                absolute_data[test_ratio][COUNT][metric_name][trial_id].append(value)
                                # One line can only match to one metric.
                                break
    # Merge metrics across different trials
    for test_ratio in TEST_RATIOS:
        for metric_name in DISTANCE_METRICS:
            data[test_ratio][DISTANCE][metric_name] = map(avg, data[test_ratio][DISTANCE][metric_name].values())
            absolute_data[test_ratio][DISTANCE][metric_name] = map(avg, absolute_data[test_ratio][DISTANCE][
                metric_name].values())
        for metric_name in COUNT_METRICS:
            data[test_ratio][COUNT][metric_name] = map(sum, data[test_ratio][COUNT][metric_name].values())
            absolute_data[test_ratio][COUNT][metric_name] = map(sum, absolute_data[test_ratio][COUNT][
                metric_name].values())
    # Compute averages, median and std.
    for metric_name in DISTANCE_METRICS:
        min_avg_distance = min([avg(absolute_data[test_ratio][DISTANCE][metric_name]) for test_ratio in TEST_RATIOS])
        for test_ratio in TEST_RATIOS:
            content += define_macro(DEFAULT_AVG_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    format_float(avg(data[test_ratio][DISTANCE][metric_name]))) + '\n'
            value = avg(absolute_data[test_ratio][DISTANCE][metric_name])
            if value == min_avg_distance:
                optimum_dic[(test_ratio, metric_name)] = value
            value = format_float(value)
            content += define_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    value) + '\n'
            content += define_macro(DEFAULT_MED_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    format_float(np.median(data[test_ratio][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_MED_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    format_float(np.median(absolute_data[test_ratio][DISTANCE][metric_name]))) + '\n'
            content += define_macro(DEFAULT_STD_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    format_float(np.std(data[test_ratio][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_STD_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    format_float(np.std(absolute_data[test_ratio][DISTANCE][metric_name]))) + '\n'
    for metric_name in COUNT_METRICS:
        max_sum_count = max(avg(data[test_ratio][COUNT][metric_name]) for test_ratio in TEST_RATIOS)
        for test_ratio in TEST_RATIOS:
            content += define_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    format_float(avg(absolute_data[test_ratio][COUNT][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_SUM_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    format_float(avg(absolute_data[test_ratio][COUNT][metric_name]))) + '\n'
            value = avg(data[test_ratio][COUNT][metric_name])
            if value == max_sum_count:
                optimum_dic[(test_ratio, metric_name)] = value
            value = format_float(value)
            content += define_macro(DEFAULT_SUM_MACRO_TEMPLATE.format(HYBRID_AVERAGE_FL, test_ratio, metric_name),
                                    value) + '\n'
    write(content, number_path)
    return data, absolute_data, optimum_dic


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
    colors = [HEX_COLORS[color] for color in
              [MAROON, LAVENDER, CYAN, PURPLE, YELLOW, RED, GREEN, BLUE, OLIVE, LIME, PINK]]
    delta = 0.3
    width = 0.35
    group_size = len(TEST_RATIOS)
    deltas = [i * delta for i in range(-(group_size - 1), group_size, 2)]
    # Coverage based, Unsat based, Hitbased, and AlloyFL
    group_data = [data[test_ratio][DISTANCE].values() for test_ratio in TEST_RATIOS]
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

    group_data = [data[test_ratio][COUNT].values() for test_ratio in TEST_RATIOS]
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
    ax2.set_ylabel('Count Metrics', fontsize=font_size)
    extra_lim = 0.02
    ax1.set_ylim(-extra_lim, 1 + extra_lim)
    max_ax2_y_value = max(max_ax2_y_value, 1)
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
               TEST_RATIOS + ['mean', 'median'] + ['better'],
               loc='upper center', bbox_to_anchor=(0.5, -0.1), fancybox=True, ncol=group_size + 3,
               handler_map={mpatches.FancyArrow: HandlerPatch(patch_func=make_legend_arrow)})
    plt.tight_layout()
    plt.savefig(figure_path, dpi=400, bbox_inches='tight', pad_inches=0.1)


def generate_table(optimum_dic, technique, table_path):
    def compute_row(header, technique, test_ratio, color_content):
        row = [color_content + header]
        for metric_name in METRICS_NAME_MAPPING:
            if metric_name in DISTANCE_METRICS:
                value = use_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(technique, test_ratio, metric_name))
            else:
                value = use_macro(DEFAULT_SUM_MACRO_TEMPLATE.format(technique, test_ratio, metric_name))
            if (test_ratio, metric_name) in optimum_dic:
                value = highlight(bold(value))
            value = color_content + value
            row.append(value)
        return row

    content = '\\begin{tabular}{r|' + 'r' * len(DISTANCE_METRICS) + '||' + 'r' * len(COUNT_METRICS) + '}\n'
    content += '\hline\n'
    content += '\TTestRatio & ' + ' & '.join(
        [use_macro(metric_name) for metric_name in METRICS_NAME_MAPPING]) + ' \\\\ \hline\n'
    coloring = True
    for test_ratio in TEST_RATIOS:
        color_content = '\cellcolor{white}'
        if coloring:
            color_content = '\cellcolor{Gray}'
        coloring = not coloring
        content += ' & '.join(compute_row(test_ratio, technique, test_ratio, color_content)) + '\\\\\n'
        if test_ratio == TEST_RATIOS[-1]:
            content += '\hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    number_path = path.join(PAPER_DIR, 'numbers',
                            'effectiveness-real-faults-test-ratio-{}-number.tex'.format(HYBRID_AVERAGE_FL))
    data, absolute_data, local_optimum_dic = collect_data_and_generate_macros(meta_dir, number_path)
    figure_path = path.join(PAPER_DIR, 'figures',
                            'effectiveness-real-faults-test-ratio-{}-violin-plot.eps'.format(
                                HYBRID_AVERAGE_FL))
    generate_violin_plot(data, figure_path, (8, 5))
    table_path = path.join(PAPER_DIR, 'tables',
                           'effectiveness-real-faults-test-ratio-{}-table.tex'.format(HYBRID_AVERAGE_FL))
    generate_table(local_optimum_dic, HYBRID_AVERAGE_FL, table_path)


if __name__ == '__main__':
    main()
