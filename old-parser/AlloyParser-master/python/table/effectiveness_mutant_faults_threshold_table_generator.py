from common import *

DEFAULT_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-{}-{}-{}-{}'
DEFAULT_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-avg-{}-{}-{}-{}'
DEFAULT_MED_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-med-{}-{}-{}-{}'
DEFAULT_STD_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-std-{}-{}-{}-{}'
DEFAULT_SUM_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-sum-{}-{}-{}-{}'
DEFAULT_WIN_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-win-{}-{}-{}-{}'
ABSOLUTE_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-absolute-{}-{}-{}-{}'
ABSOLUTE_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-absolute-avg-{}-{}-{}-{}'
ABSOLUTE_MED_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-absolute-med-{}-{}-{}-{}'
ABSOLUTE_STD_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-absolute-std-{}-{}-{}-{}'
ABSOLUTE_SUM_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-absolute-sum-{}-{}-{}-{}'
ABSOLUTE_WIN_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-absolute-win-{}-{}-{}-{}'
ABSOLUTE_VALUE = 'absolute'
PERCENTAGE = 'percentage'
OVERALL_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-threshold-overall-avg-{}-{}-{}'


def collect_data_and_generate_macros(model_name, meta_dir, number_path):
    data = OrderedDict([
        (THRESHOLD_ONE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_TWO, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_THREE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_FOUR, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_FIVE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_SIX, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_SEVEN, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_EIGHT, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_NINE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_TEN, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    absolute_data = OrderedDict([
        (THRESHOLD_ONE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_TWO, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_THREE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_FOUR, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_FIVE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_SIX, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_SEVEN, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_EIGHT, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_NINE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_TEN, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    content = ''
    for threshold in THRESHOLDS:
        # Collect effectiveness for 0.1, 0.2, ... 1.0 threshold in HybridFL.
        effectiveness_info = get_mutant_fault_meta_path(meta_dir, model_name, HYBRID_THRESHOLD_FL, OCHIAI, threshold,
                                                        EFFECTIVENESS_INFO_FILE)
        with open(effectiveness_info, 'r+') as f:
            for line in f:
                # First collect distance metrics.
                for metric_name, pattern in DISTANCE_METRICS.iteritems():
                    if metric_name not in data[threshold][DISTANCE]:
                        data[threshold][DISTANCE][metric_name] = list()
                    if metric_name not in absolute_data[threshold][DISTANCE]:
                        absolute_data[threshold][DISTANCE][metric_name] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                        value = float(num_of_explored_nodes) / int(num_of_total_nodes)
                        data[threshold][DISTANCE][metric_name].append(value)
                        # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        value = int(num_of_explored_nodes)
                        absolute_data[threshold][DISTANCE][metric_name].append(value)
                        # content += define_macro(ABSOLUTE_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        # One line can only match to one metric.
                        break
                # Then collect count metrics
                for metric_name, pattern in COUNT_METRICS.iteritems():
                    if metric_name not in data[threshold][COUNT]:
                        data[threshold][COUNT][metric_name] = list()
                    if metric_name not in absolute_data[threshold][COUNT]:
                        absolute_data[threshold][COUNT][metric_name] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                        value = int(num_of_faulty_nodes)
                        data[threshold][COUNT][metric_name].append(value)
                        # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(threshold, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        absolute_data[threshold][COUNT][metric_name].append(value)
                        # One line can only match to one metric.
                        break
    # Compute averages, median and std.
    for threshold in THRESHOLDS:
        for metric_name in DISTANCE_METRICS:
            content += define_macro(DEFAULT_AVG_MACRO_TEMPLATE.format(HYBRID_THRESHOLD_FL, model_name, threshold, metric_name),
                                    format_float(avg(data[threshold][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(HYBRID_THRESHOLD_FL, model_name, threshold, metric_name),
                                    format_float(avg(absolute_data[threshold][DISTANCE][metric_name]))) + '\n'
            content += define_macro(DEFAULT_MED_MACRO_TEMPLATE.format(HYBRID_THRESHOLD_FL, model_name, threshold, metric_name),
                                    format_float(np.median(data[threshold][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_MED_MACRO_TEMPLATE.format(HYBRID_THRESHOLD_FL, model_name, threshold, metric_name),
                                    format_float(np.median(absolute_data[threshold][DISTANCE][metric_name]))) + '\n'
            content += define_macro(DEFAULT_STD_MACRO_TEMPLATE.format(HYBRID_THRESHOLD_FL, model_name, threshold, metric_name),
                                    format_float(np.std(data[threshold][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_STD_MACRO_TEMPLATE.format(HYBRID_THRESHOLD_FL, model_name, threshold, metric_name),
                                    format_float(np.std(absolute_data[threshold][DISTANCE][metric_name]))) + '\n'
        for metric_name in COUNT_METRICS:
            content += define_macro(DEFAULT_SUM_MACRO_TEMPLATE.format(HYBRID_THRESHOLD_FL, model_name, threshold, metric_name),
                                    format_float(sum(data[threshold][COUNT][metric_name]))) + '\n'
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
    colors = [HEX_COLORS[color] for color in [MAROON, LAVENDER, CYAN, PURPLE, YELLOW, RED, GREEN, BLUE, OLIVE, LIME]]
    delta = 0.4
    width = 0.4
    group_size = len(THRESHOLDS)
    deltas = [i * delta for i in range(-(group_size - 1), group_size, 2)]
    # Coverage based, Unsat based, Hitbased, and AlloyFL
    group_data = [data[threshold][DISTANCE].values() for threshold in THRESHOLDS]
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

    group_data = [data[threshold][COUNT].values() for threshold in THRESHOLDS]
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
               THRESHOLDS + ['mean', 'median'] + ['better'],
               loc='upper center', bbox_to_anchor=(0.5, -0.1), fancybox=True, ncol=group_size + 3,
               handler_map={mpatches.FancyArrow: HandlerPatch(patch_func=make_legend_arrow)})
    plt.tight_layout()
    plt.savefig(figure_path, dpi=400, bbox_inches='tight', pad_inches=0.1)


def merge_data_and_generate_macros(overview_data, technique, number_path):
    data = OrderedDict([
        (THRESHOLD_ONE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_TWO, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_THREE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_FOUR, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_FIVE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_SIX, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_SEVEN, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_EIGHT, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_NINE, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (THRESHOLD_TEN, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    content = ''
    for model_name in MODEL_NAME_MAPPING:
        for threshold in THRESHOLDS:
            for metric_name in DISTANCE_METRICS:
                if metric_name not in data[threshold][DISTANCE]:
                    data[threshold][DISTANCE][metric_name] = list()
                data[threshold][DISTANCE][metric_name] += overview_data[model_name][threshold][DISTANCE][metric_name]
            for metric_name in COUNT_METRICS:
                if metric_name not in data[threshold][COUNT]:
                    data[threshold][COUNT][metric_name] = list()
                data[threshold][COUNT][metric_name] += overview_data[model_name][threshold][COUNT][metric_name]
    # Compute average.
    for metric_name in DISTANCE_METRICS:
        for threshold in THRESHOLDS:
            content += define_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, threshold, metric_name),
                                    format_float(avg(data[threshold][DISTANCE][metric_name])))
    for metric_name in COUNT_METRICS:
        for threshold in THRESHOLDS:
            content += define_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, threshold, metric_name),
                                    format_float(avg(data[threshold][COUNT][metric_name])))
    write(content, number_path)
    return data


def generate_table(technique, table_path):
    content = '\\begin{tabular}{' + '|r' * (len(DISTANCE_METRICS) + 1) + '|' + '|r' * len(COUNT_METRICS) + '|}\n'
    content += '\hline\n'
    content += '\TThreshold & ' + ' & '.join(
        [use_macro(metric_name) for metric_name in METRICS_NAME_MAPPING]) + ' \\\\ \hline\n'
    for threshold in THRESHOLDS:
        content += threshold + ' & ' + ' & '.join(
            [use_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, threshold, metric_name)) for metric_name in
             METRICS_NAME_MAPPING]) + ' \\\\ \hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    overview = OrderedDict()
    for model_name in MODEL_NAME_MAPPING:
        number_path = path.join(PAPER_DIR, 'numbers',
                                'effectiveness-mutant-faults-threshold-{}-{}-number.tex'.format(HYBRID_THRESHOLD_FL, model_name))
        data, absolute_data = collect_data_and_generate_macros(model_name, meta_dir, number_path)
        figure_path = path.join(PAPER_DIR, 'figures',
                                'effectiveness-mutant-faults-threshold-{}-{}-violin-plot.eps'.format(HYBRID_THRESHOLD_FL,
                                                                                                     model_name))
        generate_violin_plot(data, figure_path, (16, 4))
        overview[model_name] = absolute_data
    number_path = path.join(PAPER_DIR, 'numbers',
                            'effectiveness-mutant-faults-threshold-{}-number.tex'.format(HYBRID_THRESHOLD_FL))
    merge_data_and_generate_macros(overview, HYBRID_THRESHOLD_FL, number_path)
    table_path = path.join(PAPER_DIR, 'tables',
                           'effectiveness-mutant-faults-threshold-{}-table.tex'.format(HYBRID_THRESHOLD_FL))
    generate_table(HYBRID_THRESHOLD_FL, table_path)


if __name__ == '__main__':
    main()
