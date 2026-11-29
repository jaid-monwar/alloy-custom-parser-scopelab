__author__ = 'Kaiyuan_Wang'

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

from common import *


def generate_effectiveness_box_plot(x_labels, y_label, y_values, figure_size, target_path):
    font_size = 14
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=figure_size, dpi=100,
                                   gridspec_kw={'height_ratios': [3, 1]})
    ax1.set_ylim(90, 100)
    ax2.set_ylim(-0.1, 0.1)
    ax1.set_yticks(np.arange(90, 101, 1))
    ax2.set_yticks([0, 1])
    generate_box_plot(ax1, y_values)
    generate_box_plot(ax2, y_values)
    # ax1.axhline(y=1.0, xmin=0, xmax=1, linestyle='dashed', color='#ff8c00') # dashes=(12, 65)
    # Do not show axes
    ax1.spines['bottom'].set_visible(False)
    ax2.spines['top'].set_visible(False)
    # Remove ticks
    # ax1.xaxis.tick_top()
    ax1.tick_params(bottom='off', top='off', right='off', labeltop='off', labelbottom='off')
    ax2.xaxis.tick_bottom()
    ax2.tick_params(right='off')
    # Add diagonal slashes to truncated y-axes
    d = .005
    kwargs = dict(transform=ax1.transAxes, color='k', clip_on=False)
    ax1.plot((-d, +d), (-d, +d), **kwargs)
    ax1.plot((1 - d, 1 + d), (-d, +d), **kwargs)
    kwargs.update(transform=ax2.transAxes)
    ax2.plot((-d, +d), (1 - d, 1 + d), **kwargs)
    ax2.plot((1 - d, 1 + d), (1 - d, 1 + d), **kwargs)
    # Add global ylabel
    fig.text(0.08, 0.5, y_label, va='center', rotation='vertical', fontsize=font_size, fontweight='bold')
    plt.xticks(range(1, len(x_labels) + 1), [NAMES[x] for x in x_labels], rotation=15, fontsize=font_size,
               fontweight='bold')
    plt.tick_params(axis='x', labelsize=font_size, pad=10)
    plt.tick_params(axis='y', labelsize=font_size)
    plt.subplots_adjust(hspace=0.2)
    plt.savefig(target_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
    plt.close()


def generate_box_plot(ax, y_values):
    bp = ax.boxplot(y_values, sym='w', notch=True, patch_artist=True)
    for box in bp['boxes']:
        # change outline color
        box.set(color='#7570b3', linewidth=2)
        # change fill color
        box.set(facecolor='#1b9e77')
    for whisker in bp['whiskers']:
        whisker.set(color='#7570b3', linewidth=2)
    for cap in bp['caps']:
        cap.set(color='#7570b3', linewidth=2)
    for median in bp['medians']:
        median.set(color='#b2df8a', linewidth=2)
    for flier in bp['fliers']:
        flier.set(marker='D', markerfacecolor='#e7298a', alpha=0.5, markersize=4)


def generate_suspiciousness_box_plot(x_labels, y_label, y_values, figure_size, target_path):
    font_size = 14
    fig = plt.figure(figsize=figure_size, dpi=100)
    ax = fig.add_subplot(111)
    bp = ax.boxplot(y_values, sym='w', notch=True, patch_artist=True)
    # ax.set_ylim(bottom=0.8)
    for box in bp['boxes']:
        # change outline color
        box.set(color='#7570b3', linewidth=2)
        # change fill color
        box.set(facecolor='#1b9e77')
    for whisker in bp['whiskers']:
        whisker.set(color='#7570b3', linewidth=2)
    for cap in bp['caps']:
        cap.set(color='#7570b3', linewidth=2)
    for median in bp['medians']:
        median.set(color='#b2df8a', linewidth=2)
    for flier in bp['fliers']:
        flier.set(marker='D', markerfacecolor='#e7298a', alpha=0.5, markersize=4)
    plt.ylabel(y_label, fontsize=font_size, fontweight='bold')
    plt.xticks(range(1, len(x_labels) + 1), x_labels, rotation=15, fontsize=font_size, fontweight='bold')
    plt.yticks(np.arange(-0.1, 1.1, 0.1))
    # plt.ylim(bottom=0.9)
    plt.tick_params(axis='x', labelsize=font_size, pad=10)
    plt.tick_params(axis='y', labelsize=font_size)
    ax.get_xaxis().tick_bottom()
    ax.get_yaxis().tick_left()
    ax.axhline(y=1.0, xmin=0, xmax=1, linestyle='dashed', dashes=(12, 65), color='#ff8c00')  # (15, 55)
    plt.savefig(target_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
    plt.close()


def generate_multiple_lines_plot(line_labels, x_values, x_label, y_values_list, y_label, figure_size, target_path):
    # cmap = plt.get_cmap('gnuplot')
    # colors = [cmap(i) for i in np.linspace(0, .9, 20)]
    markers = ['H', 'o', 'v', '^', '8', 's', '*', 'D']
    colors = ['b', 'g', 'r', 'c', 'm', 'y', 'k', 'gold']
    font_size = 14
    fig, ax = plt.subplots(figsize=figure_size, dpi=100)
    ax.set_xlim(9, 101)
    # ax.set_ylim(80,101)
    for i in range(len(line_labels)):
        plt.plot(x_values, y_values_list[i], marker=markers[i], markersize=5, color=colors[i],
                 label=NAMES[line_labels[i]], linewidth=2.0)
    plt.legend(loc='best', prop={'size': 12})
    plt.xlabel(x_label, fontsize=font_size, fontweight='bold')
    plt.ylabel(y_label, fontsize=font_size, fontweight='bold')
    plt.xticks(x_values)
    # plt.yticks(np.arange(80, 101, 5))
    ax.get_xaxis().tick_bottom()
    ax.get_yaxis().tick_left()
    plt.savefig(target_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
    plt.close()


def generate_dot_plot(ax, data, upper):
    markers = ['s', 'D']
    x_range = None
    cnt = 0
    for test_type, dic in data.items():
        y_values = reduce(lambda x, y: x + y, dic.values())
        x_range = range(1, len(y_values) + 1)
        ax.set_xlim(0, 21)
        ax.plot(x_range, y_values, marker=markers[cnt], markersize=5, label=test_type, linewidth=2.0)
        cnt += 1
    if upper:
        ax.legend(loc='lower left', prop={'size': 12})
    return x_range


def generate_effectiveness_dot_plot(y_label, data, figure_size, target_path):
    font_size = 14
    fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=figure_size, dpi=100,
                                   gridspec_kw={'height_ratios': [3, 1]})
    # ax1.set_ylim(99.5,100.1)
    # ax2.set_ylim(-0.1,3.1)
    # ax1.set_yticks(np.arange(99.5, 100.1, 0.5))
    # ax2.set_yticks(np.arange(0,3.1,1))
    ax1.set_ylim(65, 101)
    ax2.set_ylim(10, 11.1)
    ax1.set_yticks(np.arange(65, 101, 5))
    ax2.set_yticks(np.arange(10, 11.1, 1))
    generate_dot_plot(ax1, data, False)
    x_range = generate_dot_plot(ax2, data, True)
    # ax1.axhline(y=1.0, xmin=0, xmax=1, linestyle='dashed', color='#ff8c00') # dashes=(12, 65)
    # Do not show axes
    ax1.spines['bottom'].set_visible(False)
    ax2.spines['top'].set_visible(False)
    # Remove ticks
    ax1.xaxis.tick_top()
    ax1.tick_params(bottom='off', top='off', right='off', labeltop='off', labelbottom='off')
    ax2.xaxis.tick_bottom()
    # ax2.xaxis.set_ticklabels([])
    ax2.tick_params(right='off', labeltop='off', labelbottom='off')
    # Add annotations
    arrow_vertical_delta = 9.7
    text_vertical_delta = arrow_vertical_delta - 0.05
    ax2.annotate('', xy=(1.9, arrow_vertical_delta), xytext=(9.7, arrow_vertical_delta),
                 arrowprops=dict(arrowstyle='->', facecolor='red'),
                 annotation_clip=False)
    ax2.annotate('student', xy=(10, text_vertical_delta), xytext=(10, text_vertical_delta),
                 annotation_clip=False, fontsize=font_size - 3)
    ax2.annotate('', xy=(12, arrow_vertical_delta), xytext=(20.1, arrow_vertical_delta),
                 arrowprops=dict(arrowstyle='<-', facecolor='red'),
                 annotation_clip=False)
    # ax2.annotate('', xy=(0.5, -0.3),xytext=(1.5,-0.3),
    #         arrowprops=dict(arrowstyle='<->',facecolor='red'),
    #         annotation_clip=False)
    ax2.annotate('farmer', xy=(0.3, text_vertical_delta), xytext=(0.3, text_vertical_delta),
                 annotation_clip=False, fontsize=font_size - 3)
    # Add diagonal slashes to truncated y-axes
    d = .005
    kwargs = dict(transform=ax1.transAxes, color='k', clip_on=False)
    ax1.plot((-d, +d), (-d, +d), **kwargs)
    ax1.plot((1 - d, 1 + d), (-d, +d), **kwargs)
    kwargs.update(transform=ax2.transAxes)
    ax2.plot((-d, +d), (1 - d, 1 + d), **kwargs)
    ax2.plot((1 - d, 1 + d), (1 - d, 1 + d), **kwargs)
    # Add global ylabel
    fig.text(0.05, 0.5, y_label, va='center', rotation='vertical', fontsize=font_size, fontweight='bold')
    # plt.legend(loc='upper left', prop={'size': 12})
    plt.xticks(x_range)
    plt.tick_params(axis='x', labelsize=font_size, pad=10)
    plt.tick_params(axis='y', labelsize=font_size)
    plt.subplots_adjust(hspace=0.2)
    plt.savefig(target_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
    plt.close()
    # ---------------
    # markers = ['s', 'D']
    #
    # fig, ax = plt.subplots(figsize=figure_size, dpi=100)
    # x_range = None
    # cnt = 0
    # for test_type, dic in data.items():
    #     y_values = reduce(lambda x,y: x + y, dic.values())
    #     x_range = range(1, len(y_values) + 1)
    #     plt.plot(x_range, y_values, marker=markers[cnt], markersize=5, label=test_type, linewidth=2.0)
    #     cnt += 1
    # ax.set_xlim(0, len(x_range) + 1)
    # ax.set_ylim(0, 100)
    # plt.legend(loc='best', prop={'size': 12})
    # plt.ylabel(y_label, fontsize = font_size, fontweight='bold')
    # plt.xticks(x_range)
    # plt.yticks(np.arange(0,100,5))
    # plt.show()
    # plt.savefig(target_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
    # plt.close()


def generate_grouped_boxplot(data, y_label, figure_size, target_path):
    def set_box_color(bp, color):
        plt.setp(bp['boxes'], color='#969696')
        for box in bp['boxes']:
            box.set(facecolor=color)
        plt.setp(bp['whiskers'], color='#969696', linestyle="-")
        plt.setp(bp['caps'], color='#969696')
        plt.setp(bp['medians'], color='#969696')
        plt.setp(bp['fliers'], marker='D', markerfacecolor='#e7298a', alpha=0.5, markersize=2)

    formula_len = len(data)
    model_len = len(data[0])
    font_size = 14
    fig = plt.figure(figsize=figure_size, dpi=100)
    ax = fig.add_subplot(111)
    colors = ['#addd8e', '#fed976', '#fc9272']
    delta = 0.8
    width = 0.6
    deltas = [-delta, 0, delta]
    for i in range(formula_len):
        bp = ax.boxplot(data[i], positions=np.array(xrange(model_len)) * formula_len + deltas[i], sym='w', notch=False,
                        patch_artist=True, widths=width)
        set_box_color(bp, colors[i])
        ax.margins(0.02)
    handles = []
    for i in range(formula_len):
        handles.append(mpatches.Patch(color=colors[i], label=FORMULAS[i]))
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.15), fancybox=True, ncol=formula_len)
    model_names = ['linked list', 'binary tree', 'full tree', 'handshake', 'nqueens', 'farmer', 'dijkstra', 'student',
                   'farmer faulty', 'student faulty']
    plt.xticks(np.arange(0, model_len * formula_len, formula_len), model_names, rotation=15, fontsize=font_size,
               fontweight='bold')
    # plt.xlim(-formula_len, model_len * formula_len)
    plt.xlim(-delta - width - 0.1, model_len * formula_len - formula_len + delta + width + 0.1)
    plt.ylabel(y_label, fontsize=font_size, fontweight='bold')
    plt.tight_layout()
    # plt.show()
    plt.savefig(target_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
