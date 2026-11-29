from common import *

DEFAULT_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-{}-{}-{}-{}'
DEFAULT_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-avg-{}-{}-{}-{}'
DEFAULT_MED_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-med-{}-{}-{}-{}'
DEFAULT_STD_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-std-{}-{}-{}-{}'
DEFAULT_SUM_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-sum-{}-{}-{}-{}'
DEFAULT_WIN_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-win-{}-{}-{}-{}'
ABSOLUTE_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-absolute-{}-{}-{}-{}'
ABSOLUTE_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-absolute-avg-{}-{}-{}-{}'
ABSOLUTE_MED_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-absolute-med-{}-{}-{}-{}'
ABSOLUTE_STD_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-absolute-std-{}-{}-{}-{}'
ABSOLUTE_SUM_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-absolute-sum-{}-{}-{}-{}'
ABSOLUTE_WIN_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-absolute-win-{}-{}-{}-{}'
ABSOLUTE_VALUE = 'absolute'
PERCENTAGE = 'percentage'
OVERALL_AVG_MACRO_TEMPLATE = 'effectiveness-mutant-fault-formula-overall-avg-{}-{}-{}'
TECHNIQUES_WITH_FORMULA = [COVERAGE_FL, MUTATION_FL, HYBRID_AVERAGE_FL]


def collect_data_and_generate_macros(technique, model_name, meta_dir, number_path):
    data = OrderedDict([
        (TARANTULA, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (OCHIAI, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (OP2, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (BARINEL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (DSTAR, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    absolute_data = OrderedDict([
        (TARANTULA, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (OCHIAI, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (OP2, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (BARINEL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (DSTAR, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    content = ''
    for formula in FORMULAS:
        # Collect effectiveness for formula Tarantula, Ochiai and Op2 in CoverageFL, MutationFL and HybridFL.
        effectiveness_info = get_mutant_fault_meta_path(meta_dir, model_name, technique, formula, 0.7,
                                                        EFFECTIVENESS_INFO_FILE)
        with open(effectiveness_info, 'r+') as f:
            for line in f:
                # First collect distance metrics.
                for metric_name, pattern in DISTANCE_METRICS.iteritems():
                    if metric_name not in data[formula][DISTANCE]:
                        data[formula][DISTANCE][metric_name] = list()
                    if metric_name not in absolute_data[formula][DISTANCE]:
                        absolute_data[formula][DISTANCE][metric_name] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                        value = float(num_of_explored_nodes) / int(num_of_total_nodes)
                        data[formula][DISTANCE][metric_name].append(value)
                        # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(formula, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        value = int(num_of_explored_nodes)
                        absolute_data[formula][DISTANCE][metric_name].append(value)
                        # content += define_macro(ABSOLUTE_MACRO_TEMPLATE.format(formula, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        # One line can only match to one metric.
                        break
                # Then collect count metrics
                for metric_name, pattern in COUNT_METRICS.iteritems():
                    if metric_name not in data[formula][COUNT]:
                        data[formula][COUNT][metric_name] = list()
                    if metric_name not in absolute_data[formula][COUNT]:
                        absolute_data[formula][COUNT][metric_name] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                        value = int(num_of_faulty_nodes)
                        data[formula][COUNT][metric_name].append(value)
                        # content += define_macro(DEFAULT_MACRO_TEMPLATE.format(formula, model_name, metric_name),
                        #                         format_float(value)) + '\n'
                        absolute_data[formula][COUNT][metric_name].append(value)
                        # One line can only match to one metric.
                        break
    # Compute averages, median and std.
    for formula in FORMULAS:
        for metric_name in DISTANCE_METRICS:
            content += define_macro(DEFAULT_AVG_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(avg(data[formula][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(avg(absolute_data[formula][DISTANCE][metric_name]))) + '\n'
            content += define_macro(DEFAULT_MED_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(np.median(data[formula][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_MED_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(np.median(absolute_data[formula][DISTANCE][metric_name]))) + '\n'
            content += define_macro(DEFAULT_STD_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(np.std(data[formula][DISTANCE][metric_name]))) + '\n'
            content += define_macro(ABSOLUTE_STD_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(np.std(absolute_data[formula][DISTANCE][metric_name]))) + '\n'
        for metric_name in COUNT_METRICS:
            content += define_macro(ABSOLUTE_AVG_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(avg(absolute_data[formula][COUNT][metric_name]))) + '\n'
            content += define_macro(DEFAULT_SUM_MACRO_TEMPLATE.format(technique, model_name, formula, metric_name),
                                    format_float(sum(data[formula][COUNT][metric_name]))) + '\n'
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
    formula_size = len(FORMULAS)
    deltas = [i * delta for i in range(-(formula_size - 1), formula_size, 2)]
    # Coverage based, Unsat based, Hitbased, and AlloyFL
    formula_data = [data[formula][DISTANCE].values() for formula in FORMULAS]
    distance_metrics_len = len(DISTANCE_METRICS)
    count_metrics_len = len(COUNT_METRICS)
    metrics_len = distance_metrics_len + count_metrics_len
    fig = plt.figure(figsize=figure_size, dpi=100)
    ax1 = fig.add_subplot(111)
    ax2 = ax1.twinx()

    violin_plots = []
    # Draw distance metrics.
    for i in range(formula_size):
        vp = ax1.violinplot(formula_data[i],
                            positions=np.array(xrange(distance_metrics_len)) * formula_size + deltas[i],
                            widths=width, showmedians=True, showmeans=True)
        set_violin_color(vp, colors[i])
        violin_plots.append(vp)
    ax1.margins(0.02)

    formula_data = [data[formula][COUNT].values() for formula in FORMULAS]
    max_ax2_y_value = 0
    # Draw count metrics.
    for i in range(formula_size):
        max_ax2_y_value = max(max_ax2_y_value, max(reduce(lambda x, y: x + y, formula_data[i])))
        vp = ax2.violinplot(formula_data[i],
                            positions=np.array(xrange(distance_metrics_len, metrics_len)) * formula_size + deltas[i],
                            widths=width, showmedians=True, showmeans=True)
        set_violin_color(vp, colors[i])
        violin_plots.append(vp)
    ax2.margins(0.02)
    ax1.axvline(x=(distance_metrics_len - 0.5) * formula_size, linestyle='dashed', linewidth=1, color="#1f77b4")
    # handles = []
    # for i in range(technique_size):
    #     handles.append(mpatches.Patch(color=colors[i], label=[BASELINE, ALLOYFL][i]))
    # plt.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.15), fancybox=True,
    #            ncol=technique_size)
    metrics_name = METRICS_NAME_MAPPING.values()
    ax1.set_xticks(np.arange(0, metrics_len * formula_size, formula_size))
    ax1.set_xticklabels(metrics_name, rotation=15, ha='right')
    ax1.set_xlim(-(formula_size - 1) * delta - width - 0.1,
                 (metrics_len - 1) * formula_size + (formula_size - 1) * delta + width + 0.1)
    ax1_yrange = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    ax1.set_yticks(ax1_yrange)
    ax1.set_yticklabels([str(e) for e in ax1_yrange])
    ax1.set_ylabel('Distance Metrics', fontsize=font_size)
    ax2.set_ylabel('TopK Metrics', fontsize=font_size)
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
    arrow1 = plt.arrow((distance_metrics_len - 0.5) * formula_size - delta, max_ax2_y_value, 0.0, -arrow_length,
                       fc=arrow_color, ec=arrow_color, head_width=head_width, head_length=head_length)
    plt.arrow((distance_metrics_len - 0.5) * formula_size + delta, max_ax2_y_value - arrow_length - head_length, 0.0,
              arrow_length, fc=arrow_color, ec=arrow_color, head_width=head_width, head_length=head_length)
    ax1.legend([violin_plots[i]['bodies'][0] for i in range(formula_size)] + [mean_line, median_line] + [arrow1],
               FORMULAS + ['mean', 'median'] + ['better'],
               loc='upper center', bbox_to_anchor=(0.5, -0.1), fancybox=True, ncol=formula_size + 3,
               handler_map={mpatches.FancyArrow: HandlerPatch(patch_func=make_legend_arrow)})
    plt.tight_layout()
    plt.savefig(figure_path, dpi=400, bbox_inches='tight', pad_inches=0.1)


def merge_data_and_generate_macros(overview_data, technique, number_path):
    data = OrderedDict([
        (TARANTULA, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (OCHIAI, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (OP2, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (BARINEL, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ])),
        (DSTAR, OrderedDict([
            (DISTANCE, OrderedDict()),
            (COUNT, OrderedDict())
        ]))
    ])
    optimum_dic = dict()
    content = ''
    for model_name in MODEL_NAME_MAPPING:
        for formula in FORMULAS:
            for metric_name in DISTANCE_METRICS:
                if metric_name not in data[formula][DISTANCE]:
                    data[formula][DISTANCE][metric_name] = list()
                data[formula][DISTANCE][metric_name] += overview_data[model_name][formula][DISTANCE][metric_name]
            for metric_name in COUNT_METRICS:
                if metric_name not in data[formula][COUNT]:
                    data[formula][COUNT][metric_name] = list()
                data[formula][COUNT][metric_name] += overview_data[model_name][formula][COUNT][metric_name]
    # Compute average.
    for metric_name in DISTANCE_METRICS:
        min_distance = min([avg(data[formula][DISTANCE][metric_name]) for formula in FORMULAS])
        for formula in FORMULAS:
            value = avg(data[formula][DISTANCE][metric_name])
            if value == min_distance:
                optimum_dic[(technique, metric_name, formula)] = value
            value = format_float(value)
            content += define_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, formula, metric_name), value) + '\n'
    for metric_name in COUNT_METRICS:
        max_count = max([avg(data[formula][COUNT][metric_name]) for formula in FORMULAS])
        for formula in FORMULAS:
            value = avg(data[formula][COUNT][metric_name])
            if value == max_count:
                optimum_dic[(technique, metric_name, formula)] = value
            value = format_float(value)
            content += define_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, formula, metric_name), value) + '\n'
    write(content, number_path)
    return data, optimum_dic


def generate_table(table_path, optimum_dic):
    def compute_row(header, technique, formula, color_content):
        row = [color_content + header]
        for metric_name in METRICS_NAME_MAPPING:
            value = '{}'.format(use_macro(OVERALL_AVG_MACRO_TEMPLATE.format(technique, formula, metric_name)))
            if (technique, metric_name, formula) in optimum_dic:
                value = star(bold(value))
            value = color_content + value
            row.append(value)
        return row

    content = '\\begin{tabular}{' + 'R{1cm}' * (len(DISTANCE_METRICS) + 2) + '|' + 'R{1cm}' * len(COUNT_METRICS) + '}\n'
    content += '\hline\n'
    content += '\multicolumn{2}{c}{\TFormula} & ' + ' & '.join(
        [use_macro(metric_name) for metric_name in METRICS_NAME_MAPPING]) + ' \\\\ \hline\n'
    for technique in TECHNIQUES_WITH_FORMULA:
        coloring = True
        for formula in FORMULAS:
            if formula == FORMULAS[0]:
                content += '\parbox[t]{2mm}{\multirow{' + str(
                    len(FORMULAS)) + '}{*}{\\rotatebox[origin=R{1cm}]{90}{' + use_macro(technique) + '}}} & '
            else:
                content += ' & '
            color_content = '\cellcolor{white}'
            if coloring:
                color_content = '\cellcolor{Gray}'
            coloring = not coloring
            tail = '\\\\\n'
            # tail = '\\\\ \cline{2-' + str(column_num) + '}\n'
            # if formula == FORMULAS[-1]:
            #     tail = '\\\\ \hline\n'
            content += ' & '.join(compute_row(use_macro(formula), technique, formula, color_content)) + tail
        if technique != TECHNIQUES_WITH_FORMULA[-1]:
            content += '\hline\hline\n'
        else:
            content += '\hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    optimum_dic = dict()
    for technique in [COVERAGE_FL, MUTATION_FL, HYBRID_AVERAGE_FL]:
        overview = OrderedDict()
        for model_name in MODEL_NAME_MAPPING:
            number_path = path.join(PAPER_DIR, 'numbers',
                                    'effectiveness-mutant-faults-formula-{}-{}-number.tex'.format(technique,
                                                                                                  model_name))
            data, absolute_data = collect_data_and_generate_macros(technique, model_name, meta_dir, number_path)
            figure_path = path.join(PAPER_DIR, 'figures',
                                    'effectiveness-mutant-faults-formula-{}-{}-violin-plot.eps'.format(technique,
                                                                                                       model_name))
            generate_violin_plot(data, figure_path, (8, 5))
            overview[model_name] = absolute_data
        number_path = path.join(PAPER_DIR, 'numbers',
                                'effectiveness-mutant-faults-formula-{}-number.tex'.format(technique))
        data, local_optimum_dic = merge_data_and_generate_macros(overview, technique, number_path)
        optimum_dic.update(local_optimum_dic)
    table_path = path.join(PAPER_DIR, 'tables', 'effectiveness-mutant-faults-formula-all-techniques-table.tex')
    generate_table(table_path, optimum_dic)


if __name__ == '__main__':
    main()
