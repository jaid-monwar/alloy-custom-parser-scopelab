from common import *
import matplotlib.pyplot as plt
import numpy as np


def collect_data(meta_dir):
    '''
    Collect effectiveness metrics for each fault localization technique and display these metrics for each project.
    '''
    data_by_model = OrderedDict()
    for model_name, display_name in MODEL_NAME_MAPPING.iteritems():
        data_by_fl = OrderedDict([
            (COVERAGE_FL, OrderedDict([
                (DISTANCE, OrderedDict()),
                (COUNT, OrderedDict())
            ])),
            (MUTATION_FL, OrderedDict([
                (DISTANCE, OrderedDict()),
                (COUNT, OrderedDict())
            ]))
        ])
        # First collect data for coverage.
        baseline_effectiveness_info = path.join(meta_dir, COVERAGE_FL, '2nd', model_name, '100', EFFECTIVENESS_INFO_FILE)
        with open(baseline_effectiveness_info, 'r+') as f:
            for line in f:
                # First collect distance metrics.
                for metric, pattern in DISTANCE_METRICS.iteritems():
                    if metric not in data_by_fl[COVERAGE_FL][DISTANCE]:
                        data_by_fl[COVERAGE_FL][DISTANCE][metric] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                        data_by_fl[COVERAGE_FL][DISTANCE][metric].append(
                            float(num_of_explored_nodes) / int(num_of_total_nodes))
                        # One line can only match to one metric.
                        break
                # Then collect count metrics
                for metric, pattern in COUNT_METRICS.iteritems():
                    if metric not in data_by_fl[COVERAGE_FL][COUNT]:
                        data_by_fl[COVERAGE_FL][COUNT][metric] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                        data_by_fl[COVERAGE_FL][COUNT][metric].append(int(num_of_faulty_nodes))
                        # One line can only match to one metric.
                        break
        # Then collect data for alloyfl.
        alloyfl_effectiveness_info = path.join(meta_dir, MUTATION_FL, '2nd', model_name, 'ochiai', '100',
                                               EFFECTIVENESS_INFO_FILE)
        with open(alloyfl_effectiveness_info, 'r+') as f:
            for line in f:
                # First collect distance metrics.
                for metric, pattern in DISTANCE_METRICS.iteritems():
                    if metric not in data_by_fl[MUTATION_FL][DISTANCE]:
                        data_by_fl[MUTATION_FL][DISTANCE][metric] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_explored_nodes, num_of_total_nodes = matcher.groups()
                        data_by_fl[MUTATION_FL][DISTANCE][metric].append(
                            float(num_of_explored_nodes) / int(num_of_total_nodes))
                        # One line can only match to one metric.
                        break
                # Then collect count metrics
                for metric, pattern in COUNT_METRICS.iteritems():
                    if metric not in data_by_fl[MUTATION_FL][COUNT]:
                        data_by_fl[MUTATION_FL][COUNT][metric] = list()
                    matcher = re.match(pattern, line)
                    if matcher:
                        found_fault, num_of_faulty_nodes, num_of_total_nodes = matcher.groups()
                        data_by_fl[MUTATION_FL][COUNT][metric].append(int(num_of_faulty_nodes))
                        # One line can only match to one metric.
                        break
        # Save to data_by_model
        data_by_model[model_name] = data_by_fl
    return data_by_model


def generate_box_plot(data_by_model, figure_dir, figure_size):
    def set_box_color(bp, color):
        plt.setp(bp['boxes'], color='#969696')
        for box in bp['boxes']:
            box.set(facecolor=color)
        plt.setp(bp['whiskers'], color='#969696', linestyle="-")
        plt.setp(bp['caps'], color='#969696')
        plt.setp(bp['medians'], color='#969696')
        plt.setp(bp['fliers'], marker='D', markerfacecolor='#e7298a', alpha=0.5, markersize=2)

    font_size = 14
    colors = ['#fc9272', '#addd8e']
    delta = 0.3
    width = 0.35
    deltas = [-delta, delta]
    # Baseline and AlloyFL
    technique_size = 2
    distance_metrics_len = len(DISTANCE_METRICS)
    count_metrics_len = len(COUNT_METRICS)
    metrics_len = distance_metrics_len + count_metrics_len
    for model_name, data_by_fl in data_by_model.iteritems():
        fig = plt.figure(figsize=figure_size, dpi=100)
        ax1 = fig.add_subplot(111)
        ax2 = ax1.twinx()
        technique_data = [data_by_fl[COVERAGE_FL][DISTANCE].values(), data_by_fl[MUTATION_FL][DISTANCE].values()]
        boxplots = []
        # Draw distance metrics.
        for i in range(technique_size):
            bp = ax1.boxplot(technique_data[i],
                             positions=np.array(xrange(distance_metrics_len)) * technique_size + deltas[i], sym='w',
                             notch=False, patch_artist=True, widths=width)
            set_box_color(bp, colors[i])
            boxplots.append(bp)
        ax1.margins(0.02)
        technique_data = [data_by_fl[COVERAGE_FL][COUNT].values(), data_by_fl[MUTATION_FL][COUNT].values()]
        # Draw count metrics.
        for i in range(technique_size):
            bp = ax2.boxplot(technique_data[i],
                             positions=np.array(xrange(distance_metrics_len, metrics_len)) * technique_size + deltas[i],
                             sym='w', notch=False, patch_artist=True, widths=width)
            set_box_color(bp, colors[i])
            boxplots.append(bp)
        ax2.margins(0.02)
        ax1.axvline(x=(distance_metrics_len - 1) * 2 + 1, linestyle='dashed', linewidth=1, color="#1f77b4")
        # handles = []
        # for i in range(technique_size):
        #     handles.append(mpatches.Patch(color=colors[i], label=[BASELINE, ALLOYFL][i]))
        # plt.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.15), fancybox=True,
        #            ncol=technique_size)
        metrics_name = METRICS_NAME_MAPPING.values()
        ax1.set_xticks(np.arange(0, metrics_len * technique_size, technique_size))
        ax1.set_xticklabels(metrics_name, rotation=15, ha='right')
        ax1.set_xlim(-delta - width - 0.1, metrics_len * technique_size - technique_size + delta + width + 0.1)
        ax1.set_ylabel('Distance Metrics', fontsize=font_size)
        ax2.set_ylabel('Count Metrics', fontsize=font_size)
        ax1.legend([boxplots[0]['boxes'][0], boxplots[1]['boxes'][0]], [COVERAGE_FL, MUTATION_FL], loc='upper center',
                   bbox_to_anchor=(0.5, -0.15), fancybox=True, ncol=technique_size)
        plt.tight_layout()
        # plt.show()
        # return
        figure_path = path.join(figure_dir, 'effectiveness-per-model-{}.eps'.format(model_name))
        plt.savefig(figure_path, dpi=400, bbox_inches='tight', pad_inches=0.1)


def generate_violin_plot(data_by_model, figure_dir, figure_size):
    def set_violin_color(vp, color):
        for pc in vp['bodies']:
            pc.set_facecolor(color)
            pc.set_edgecolor('#969696')
            pc.set_alpha(1)
        vp['cbars'].set_alpha(0)
        vp['cmins'].set_edgecolor('#969696')
        vp['cmaxes'].set_edgecolor('#969696')
        # vp['cmeans'].set_edgecolor('#969696')
        vp['cmedians'].set_edgecolor('#969696')

    font_size = 14
    colors = ['#fc9272', '#addd8e']
    delta = 0.3
    width = 0.35
    deltas = [-delta, delta]
    # Baseline and AlloyFL
    technique_size = 2
    distance_metrics_len = len(DISTANCE_METRICS)
    count_metrics_len = len(COUNT_METRICS)
    metrics_len = distance_metrics_len + count_metrics_len
    for model_name, data_by_fl in data_by_model.iteritems():
        fig = plt.figure(figsize=figure_size, dpi=100)
        ax1 = fig.add_subplot(111)
        ax2 = ax1.twinx()
        technique_data = [data_by_fl[COVERAGE_FL][DISTANCE].values(), data_by_fl[MUTATION_FL][DISTANCE].values()]
        violin_plots = []
        # Draw distance metrics.
        for i in range(technique_size):
            vp = ax1.violinplot(technique_data[i],
                                positions=np.array(xrange(distance_metrics_len)) * technique_size + deltas[i],
                                widths=width, showmedians=True)
            set_violin_color(vp, colors[i])
            violin_plots.append(vp)
        ax1.margins(0.02)
        technique_data = [data_by_fl[COVERAGE_FL][COUNT].values(), data_by_fl[MUTATION_FL][COUNT].values()]
        # Draw count metrics.
        for i in range(technique_size):
            vp = ax2.violinplot(technique_data[i],
                                positions=np.array(xrange(distance_metrics_len, metrics_len)) * technique_size + deltas[
                                    i], widths=width, showmedians=True)
            set_violin_color(vp, colors[i])
            violin_plots.append(vp)
        ax2.margins(0.02)
        ax1.axvline(x=(distance_metrics_len - 1) * 2 + 1, linestyle='dashed', linewidth=1, color="#1f77b4")
        # handles = []
        # for i in range(technique_size):
        #     handles.append(mpatches.Patch(color=colors[i], label=[BASELINE, ALLOYFL][i]))
        # plt.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.15), fancybox=True,
        #            ncol=technique_size)
        metrics_name = METRICS_NAME_MAPPING.values()
        ax1.set_xticks(np.arange(0, metrics_len * technique_size, technique_size))
        ax1.set_xticklabels(metrics_name, rotation=15, ha='right')
        ax1.set_xlim(-delta - width - 0.1, metrics_len * technique_size - technique_size + delta + width + 0.1)
        ax1_yrange = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
        ax1.set_yticks(ax1_yrange)
        ax1.set_yticklabels([str(e) for e in ax1_yrange])
        ax2.set_yticks(np.arange(0, 3, 1))
        ax2.set_yticklabels(['0', '1', '2'])
        ax1.set_ylabel('Distance Metrics', fontsize=font_size)
        ax2.set_ylabel('Count Metrics', fontsize=font_size)
        ax1.legend([violin_plots[0]['bodies'][0], violin_plots[1]['bodies'][0]], [COVERAGE_FL, MUTATION_FL],
                   loc='upper center', bbox_to_anchor=(0.5, -0.1), fancybox=True, ncol=technique_size)
        plt.tight_layout()
        # plt.show()
        # return
        figure_path = path.join(figure_dir, 'effectiveness-per-model-{}.eps'.format(model_name))
        plt.savefig(figure_path, dpi=400, bbox_inches='tight', pad_inches=0.1)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'sample50')
    data_by_model = collect_data(meta_dir)
    figure_dir = path.join(PAPER_DIR, 'figures')
    # generate_box_plot(data_by_model, figure_dir, (9, 5))
    generate_violin_plot(data_by_model, figure_dir, (6, 5))


if __name__ == '__main__':
    main()
