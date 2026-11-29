from collections import defaultdict
from collections import OrderedDict
from os import path
from os import listdir
import re
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.legend_handler import HandlerPatch
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
from math import ceil
import random
import operator

NAMES = OrderedDict([
    ('singlyLinkedList', 'List'),
    ('binaryTree', 'BinaryTree'),
    ('fullTree', 'FullTree'),
    ('handshake', 'Handshake'),
    ('nqueens', 'NQueens'),
    ('farmer', 'Farmer'),
    ('dijkstra', 'Dijkstra'),
    ('student', 'Student'),
    ('farmerFaulty', 'FarmerFaulty'),
    # ('dijkstraFaulty', 'DijkstraFaulty'),
    ('studentFaulty', 'StudentFaulty')
])

MODEL_NAME_MAPPING = OrderedDict([
    ('addr', 'addr'),
    ('arr', 'array'),
    ('balancedBST', 'bst'),
    ('bempl', 'bempl'),
    # ('binaryTree', 'bt'),
    ('cd', 'cd'),
    ('ctree', 'ctree'),
    # ('dijkstra', 'dijkstra'),
    ('dll', 'dll'),
    ('farmer', 'farmer'),
    ('fsm', 'fsm'),
    # ('fullTree', 'fullTree'),
    ('grade', 'grade'),
    # ('handshake', 'hshake'),
    # ('nqueens', 'nqueens'),
    ('other', 'other'),
    ('student', 'scl'),
    # ('sll', 'sll'),
])

MODEL_SCOPE_MAPPING = OrderedDict([
    ('addr', 3),
    ('arr', 3),
    ('balancedBST', 4),
    ('bempl', 3),
    ('binaryTree', 3),
    ('cd', 3),
    ('ctree', 3),
    ('dijkstra', 3),
    ('dll', 3),
    ('farmer', 4),
    ('fsm', 3),
    ('fullTree', 3),
    ('grade', 3),
    ('handshake', 4),
    ('nqueens', 4),
    ('other', 3),
    ('student', 3),
    ('sll', 3),
])

MODELS = [
    'addr',
    'arr',
    'balancedBST',
    'bempl',
    'binaryTree',
    'cd',
    'ctree',
    'dijkstra',
    'dll',
    'farmer',
    'fsm',
    'fullTree',
    'grade',
    'handshake',
    'nqueens',
    'other',
    'student',
    'sll',
]

REAL_FAULTS = OrderedDict([
    ('farmerFaulty', ['farmerFaulty']),
    # ('dijkstraFaulty', ['dijkstraFaulty']),
    ('studentFaulty', [
        'student0',
        'student2',
        'student3',
        'student4',
        'student5',
        'student6',
        'student7',
        'student8',
        'student9',
        'student10',
        'student11',
        'student12',
        'student13',
        'student14',
        'student15',
        'student16',
        'student17',
        'student18',
        'student19'
    ])
])

NAME = 'name'
FAULT_COUNT = 'fault-count'
FAULT_COUNT_MACRO_TEMPLATE = '{}-fault-count'
TOTAL_FAULT_COUNT_MACRO_TEMPLATE = 'total-fault-count'

REAL_FAULTS_INFO = OrderedDict([
    ('addrFaulty', {
        NAME: 'addr1',
        FAULT_COUNT: 1,
    }),
    ('arr1', {
        NAME: 'arr1',
        FAULT_COUNT: 1,
    }),
    ('arr2', {
        NAME: 'arr2',
        FAULT_COUNT: 2,
    }),
    ('arr3', {
        NAME: 'arr3',
        FAULT_COUNT: 1,
    }),
    ('arr4', {
        NAME: 'arr4',
        FAULT_COUNT: 1,
    }),
    ('arr5', {
        NAME: 'arr5',
        FAULT_COUNT: 1,
    }),
    ('arr6', {
        NAME: 'arr6',
        FAULT_COUNT: 1,
    }),
    ('arr7', {
        NAME: 'arr7',
        FAULT_COUNT: 2,
    }),
    ('arr8', {
        NAME: 'arr8',
        FAULT_COUNT: 1,
    }),
    ('arr9', {
        NAME: 'arr9',
        FAULT_COUNT: 1
    }),
    ('arr10', {
        NAME: 'arr10',
        FAULT_COUNT: 1,
    }),
    ('arr11', {
        NAME: 'arr11',
        FAULT_COUNT: 1,
    }),
    ('balancedBST1', {
        NAME: 'bst1',
        FAULT_COUNT: 1,
    }),
    ('balancedBST2', {
        NAME: 'bst2',
        FAULT_COUNT: 4,
    }),
    ('balancedBST3', {
        NAME: 'bst3',
        FAULT_COUNT: 3,
    }),
    ('balancedBST4', {
        NAME: 'bst4',
        FAULT_COUNT: 3,
    }),
    ('balancedBST5', {
        NAME: 'bst5',
        FAULT_COUNT: 1,
    }),
    ('balancedBST6', {
        NAME: 'bst6',
        FAULT_COUNT: 1,
    }),
    ('balancedBST7', {
        NAME: 'bst7',
        FAULT_COUNT: 1,
    }),
    ('balancedBST8', {
        NAME: 'bst8',
        FAULT_COUNT: 3,
    }),
    ('balancedBST9', {
        NAME: 'bst9',
        FAULT_COUNT: 1,
    }),
    ('balancedBST10', {
        NAME: 'bst10',
        FAULT_COUNT: 4,
    }),
    ('balancedBST11', {
        NAME: 'bst11',
        FAULT_COUNT: 2,
    }),
    ('balancedBST12', {
        NAME: 'bst12',
        FAULT_COUNT: 2,
    }),
    ('balancedBST13', {
        NAME: 'bst13',
        FAULT_COUNT: 1,
    }),
    ('balancedBST14', {
        NAME: 'bst14',
        FAULT_COUNT: 1,
    }),
    ('balancedBST15', {
        NAME: 'bst15',
        FAULT_COUNT: 1,
    }),
    ('balancedBST16', {
        NAME: 'bst16',
        FAULT_COUNT: 1,
    }),
    ('balancedBST17', {
        NAME: 'bst17',
        FAULT_COUNT: 3,
    }),
    ('balancedBST18', {
        NAME: 'bst18',
        FAULT_COUNT: 2,
    }),
    ('balancedBST19', {
        NAME: 'bst19',
        FAULT_COUNT: 3,
    }),
    ('balancedBST20', {
        NAME: 'bst20',
        FAULT_COUNT: 2,
    }),
    ('balancedBST21', {
        NAME: 'bst21',
        FAULT_COUNT: 1,
    }),
    ('balancedBST22', {
        NAME: 'bst22',
        FAULT_COUNT: 4,
    }),
    ('bemplFaulty', {
        NAME: 'bempl1',
        FAULT_COUNT: 1,
    }),
    ('cd1', {
        NAME: 'cd1',
        FAULT_COUNT: 2,
    }),
    ('cd2', {
        NAME: 'cd2',
        FAULT_COUNT: 1,
    }),
    ('cd3', {
        NAME: 'cd3',
        FAULT_COUNT: 2,
    }),
    ('ctreeFaulty', {
        NAME: 'ctree1',
        FAULT_COUNT: 1,
    }),
    ('dll1', {
        NAME: 'dll1',
        FAULT_COUNT: 2,
    }),
    ('dll2', {
        NAME: 'dll2',
        FAULT_COUNT: 2,
    }),
    ('dll3', {
        NAME: 'dll3',
        FAULT_COUNT: 3,
    }),
    ('dll4', {
        NAME: 'dll4',
        FAULT_COUNT: 1,
    }),
    ('dll5', {
        NAME: 'dll5',
        FAULT_COUNT: 2,
    }),
    ('dll6', {
        NAME: 'dll6',
        FAULT_COUNT: 2,
    }),
    ('dll7', {
        NAME: 'dll7',
        FAULT_COUNT: 2,
    }),
    ('dll8', {
        NAME: 'dll8',
        FAULT_COUNT: 1,
    }),
    ('dll9', {
        NAME: 'dll9',
        FAULT_COUNT: 1,
    }),
    ('dll10', {
        NAME: 'dll10',
        FAULT_COUNT: 1,
    }),
    ('dll11', {
        NAME: 'dll11',
        FAULT_COUNT: 1,
    }),
    ('dll12', {
        NAME: 'dll12',
        FAULT_COUNT: 1,
    }),
    ('dll13', {
        NAME: 'dll13',
        FAULT_COUNT: 1,
    }),
    ('dll14', {
        NAME: 'dll14',
        FAULT_COUNT: 2,
    }),
    ('dll15', {
        NAME: 'dll15',
        FAULT_COUNT: 2,
    }),
    ('dll16', {
        NAME: 'dll16',
        FAULT_COUNT: 1,
    }),
    ('dll17', {
        NAME: 'dll17',
        FAULT_COUNT: 3,
    }),
    ('dll18', {
        NAME: 'dll18',
        FAULT_COUNT: 4,
    }),
    ('dll19', {
        NAME: 'dll19',
        FAULT_COUNT: 1,
    }),
    ('dll20', {
        NAME: 'dll20',
        FAULT_COUNT: 3,
    }),
    ('farmerFaulty', {
        NAME: 'farmer1',
        FAULT_COUNT: 1,
    }),
    ('fsm1', {
        NAME: 'fsm1',
        FAULT_COUNT: 2,
    }),
    ('fsm2', {
        NAME: 'fsm2',
        FAULT_COUNT: 1,
    }),
    ('fsm3', {
        NAME: 'fsm3',
        FAULT_COUNT: 1,
    }),
    ('fsm4', {
        NAME: 'fsm4',
        FAULT_COUNT: 2,
    }),
    ('fsm5', {
        NAME: 'fsm5',
        FAULT_COUNT: 3,
    }),
    ('fsm6', {
        NAME: 'fsm6',
        FAULT_COUNT: 1,
    }),
    ('fsm7', {
        NAME: 'fsm7',
        FAULT_COUNT: 2,
    }),
    ('fsm8', {
        NAME: 'fsm8',
        FAULT_COUNT: 1,
    }),
    ('fsm9', {
        NAME: 'fsm9',
        FAULT_COUNT: 5,
    }),
    ('gradeFaulty', {
        NAME: 'grade1',
        FAULT_COUNT: 1,
    }),
    ('otherFaulty', {
        NAME: 'other1',
        FAULT_COUNT: 1,
    }),
    ('student1', {
        NAME: 'scl1',
        FAULT_COUNT: 1,
    }),
    ('student2', {
        NAME: 'scl2',
        FAULT_COUNT: 2,
    }),
    ('student3', {
        NAME: 'scl3',
        FAULT_COUNT: 3,
    }),
    ('student4', {
        NAME: 'scl4',
        FAULT_COUNT: 1,
    }),
    ('student5', {
        NAME: 'scl5',
        FAULT_COUNT: 1,
    }),
    ('student6', {
        NAME: 'scl6',
        FAULT_COUNT: 4,
    }),
    ('student7', {
        NAME: 'scl7',
        FAULT_COUNT: 3,
    }),
    ('student8', {
        NAME: 'scl8',
        FAULT_COUNT: 1,
    }),
    ('student9', {
        NAME: 'scl9',
        FAULT_COUNT: 1,
    }),
    ('student10', {
        NAME: 'scl10',
        FAULT_COUNT: 1,
    }),
    ('student11', {
        NAME: 'scl11',
        FAULT_COUNT: 1,
    }),
    ('student12', {
        NAME: 'scl12',
        FAULT_COUNT: 2,
    }),
    ('student13', {
        NAME: 'scl13',
        FAULT_COUNT: 1,
    }),
    ('student14', {
        NAME: 'scl14',
        FAULT_COUNT: 4,
    }),
    ('student15', {
        NAME: 'scl15',
        FAULT_COUNT: 1,
    }),
    ('student16', {
        NAME: 'scl16',
        FAULT_COUNT: 4,
    }),
    ('student17', {
        NAME: 'scl17',
        FAULT_COUNT: 2,
    }),
    ('student18', {
        NAME: 'scl18',
        FAULT_COUNT: 3,
    }),
    ('student19', {
        NAME: 'scl19',
        FAULT_COUNT: 3,
    }),
])

CONSTANT_MACRO_NAME = 'macro-name'
CONSTANT_REAL_FAULT_NAMES = 'real-fault-names'
REAL_FAULTY_MODEL_NUM = '{}-faulty-model-num'

# REAL_FAULTS_NAME_MAPPING = OrderedDict([
#     ('addrFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'addr'),
#         (CONSTANT_REAL_FAULT_NAMES, ['addr{}'.format(i) for i in range(1, 2)])
#     ])),
#     ('arrFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'arr'),
#         (CONSTANT_REAL_FAULT_NAMES, ['arr{}'.format(i) for i in range(1, 12)])
#     ])),
#     ('balancedBSTFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'balancedBST'),
#         (CONSTANT_REAL_FAULT_NAMES, ['balancedBST{}'.format(i) for i in range(1, 23)])
#     ])),
#     ('bemplFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'bempl'),
#         (CONSTANT_REAL_FAULT_NAMES, ['bempl{}'.format(i) for i in range(1, 2)])
#     ])),
#     ('cdFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'cd'),
#         (CONSTANT_REAL_FAULT_NAMES, ['cd{}'.format(i) for i in range(1, 3)])
#     ])),
#     ('ctreeFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'ctree'),
#         (CONSTANT_REAL_FAULT_NAMES, ['ctree{}'.format(i) for i in range(1, 2)])
#     ])),
#     ('dllFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'dll'),
#         (CONSTANT_REAL_FAULT_NAMES, ['dll{}'.format(i) for i in range(1, 21)])
#     ])),
#     ('farmerFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'farmer'),
#         (CONSTANT_REAL_FAULT_NAMES, ['farmer{}'.format(i) for i in range(1, 2)])
#     ])),
#     ('fsmFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'fsm'),
#         (CONSTANT_REAL_FAULT_NAMES, ['fsm{}'.format(i) for i in range(1, 10)])
#     ])),
#     ('gradeFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'grade'),
#         (CONSTANT_REAL_FAULT_NAMES, ['grade{}'.format(i) for i in range(1, 2)])
#     ])),
#     ('otherFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'other'),
#         (CONSTANT_REAL_FAULT_NAMES, ['other{}'.format(i) for i in range(1, 2)])
#     ])),
#     ('studentFaulty', OrderedDict([
#         (CONSTANT_MACRO_NAME, 'sll'),
#         (CONSTANT_REAL_FAULT_NAMES, ['student{}'.format(i) for i in range(1, 21)])
#     ])),
# ])

TARANTULA = 'tarantula'
OCHIAI = 'ochiai'
OP2 = 'op2'
BARINEL = 'barinel'
DSTAR = 'dstar'

FORMULAS = [
    TARANTULA,
    OCHIAI,
    OP2,
    BARINEL,
    DSTAR
]

TEST_SPLITS = [str(split) for split in range(10, 101, 10)]

COVERAGE_FL = 'coveragefl'
UNSAT_FL = 'unsatfl'
SAT_UNSAT_FL = 'satunsatfl'
MUTATION_FL = 'mutationfl'
HYBRID_THRESHOLD_FL = 'hybridfl_threshold'
HYBRID_AVERAGE_FL = 'hybridfl'
ADVANCED_HYBRID_AVERAGE_FL = 'advanced_hybridfl'

# Remove SAT_UNSAT_FL for now.
COVERAGE_BASED_TECHNIQUES = [UNSAT_FL, COVERAGE_FL]
# Remove ADVANCED_HYBRID_AVERAGE_FL for now.
MUTATION_BASED_TECHNIQUES = [MUTATION_FL, HYBRID_AVERAGE_FL]
TECHNIQUES = COVERAGE_BASED_TECHNIQUES + MUTATION_BASED_TECHNIQUES

TECHNIQUE_NAME_MAPPING = OrderedDict([
    (UNSAT_FL, 'Un'),
    (COVERAGE_FL, 'Co'),
    # (SAT_UNSAT_FL, 'Su'),
    (MUTATION_FL, 'Mu'),
    (HYBRID_AVERAGE_FL, 'Hy'),
    # (ADVANCED_HYBRID_AVERAGE_FL, 'Ad')
])

DISTANCE = 'distance'
COUNT = 'count'

METRICS_NAME_MAPPING = OrderedDict([
    ('nnud1', 'nnud-1'),
    ('nnud5', 'nnud-5'),
    ('nnud10', 'nnud-10'),
    ('nnd', 'nnd'),
    ('nndw', 'nndw'),
    ('top1_exact', 'top-1'),
    ('top5_exact', 'top-5'),
    ('top10_exact', 'top-10'),
    # ('top1_sub', 'top1 sub'),
    # ('top5_sub', 'top5 sub'),
    # ('top10_sub', 'top10 sub')
])

DISTANCE_METRICS = OrderedDict([
    ('nnud1',
     '.*NearestNeighborUpwardDownwardReporter, FoundFault: (.*), StartFromTop 1, NumOfExploredNodes: (\\d+), NumOfTotalNodes: (\\d+).*'),
    ('nnud5',
     '.*NearestNeighborUpwardDownwardReporter, FoundFault: (.*), StartFromTop 5, NumOfExploredNodes: (\\d+), NumOfTotalNodes: (\\d+).*'),
    ('nnud10',
     '.*NearestNeighborUpwardDownwardReporter, FoundFault: (.*), StartFromTop 10, NumOfExploredNodes: (\\d+), NumOfTotalNodes: (\\d+).*'),
    ('nnd',
     '.*NearestNeighborDownwardReporter, FoundFault: (.*), NumOfExploredNodes: (\\d+), NumOfTotalNodes: (\\d+).*'),
    ('nndw',
     '.*WorstCaseDownwardReporter, FoundFault: (.*), NumOfExploredNodes: (\\d+), NumOfTotalNodes: (\\d+).*'),
])

COUNT_METRICS = OrderedDict([
    ('top1_exact',
     '.*TopKExactMatchReporter, FoundFault: (.*), NumOfFaultyNodesInTop 1: (\\d+), NumOfTotalNodes: (\\d+).*'),
    ('top5_exact',
     '.*TopKExactMatchReporter, FoundFault: (.*), NumOfFaultyNodesInTop 5: (\\d+), NumOfTotalNodes: (\\d+).*'),
    ('top10_exact',
     '.*TopKExactMatchReporter, FoundFault: (.*), NumOfFaultyNodesInTop 10: (\\d+), NumOfTotalNodes: (\\d+).*'),
    # ('top1_sub',
    #  '.*TopKSubMatchReporter, FoundFault: (.*), NumOfFaultyNodesInTop 1: (\\d+), NumOfTotalNodes: (\\d+).*'),
    # ('top5_sub',
    #  '.*TopKSubMatchReporter, FoundFault: (.*), NumOfFaultyNodesInTop 5: (\\d+), NumOfTotalNodes: (\\d+).*'),
    # ('top10_sub',
    #  '.*TopKSubMatchReporter, FoundFault: (.*), NumOfFaultyNodesInTop 10: (\\d+), NumOfTotalNodes: (\\d+).*'),
])

EFFECTIVENESS_METRICS = OrderedDict([
    (DISTANCE, DISTANCE_METRICS),
    (COUNT, COUNT_METRICS)
])

EFFECTIVENESS_INFO_FILE = 'eff.info'

THRESHOLD_ONE = '0.1'
THRESHOLD_TWO = '0.2'
THRESHOLD_THREE = '0.3'
THRESHOLD_FOUR = '0.4'
THRESHOLD_FIVE = '0.5'
THRESHOLD_SIX = '0.6'
THRESHOLD_SEVEN = '0.7'
THRESHOLD_EIGHT = '0.8'
THRESHOLD_NINE = '0.9'
THRESHOLD_TEN = '1.0'

THRESHOLDS = [
    THRESHOLD_ONE,
    THRESHOLD_TWO,
    THRESHOLD_THREE,
    THRESHOLD_FOUR,
    THRESHOLD_FIVE,
    THRESHOLD_SIX,
    THRESHOLD_SEVEN,
    THRESHOLD_EIGHT,
    THRESHOLD_NINE,
    THRESHOLD_TEN
]

MUTATION_FL_PROPORTION_ZERO = '0.0'
MUTATION_FL_PROPORTION_ONE = '0.1'
MUTATION_FL_PROPORTION_TWO = '0.2'
MUTATION_FL_PROPORTION_THREE = '0.3'
MUTATION_FL_PROPORTION_FOUR = '0.4'
MUTATION_FL_PROPORTION_FIVE = '0.5'
MUTATION_FL_PROPORTION_SIX = '0.6'
MUTATION_FL_PROPORTION_SEVEN = '0.7'
MUTATION_FL_PROPORTION_EIGHT = '0.8'
MUTATION_FL_PROPORTION_NINE = '0.9'
MUTATION_FL_PROPORTION_TEN = '1.0'

MUTATION_FL_PROPORTIONS = [
    MUTATION_FL_PROPORTION_ZERO,
    MUTATION_FL_PROPORTION_ONE,
    MUTATION_FL_PROPORTION_TWO,
    MUTATION_FL_PROPORTION_THREE,
    MUTATION_FL_PROPORTION_FOUR,
    MUTATION_FL_PROPORTION_FIVE,
    MUTATION_FL_PROPORTION_SIX,
    MUTATION_FL_PROPORTION_SEVEN,
    MUTATION_FL_PROPORTION_EIGHT,
    MUTATION_FL_PROPORTION_NINE,
    MUTATION_FL_PROPORTION_TEN
]

TEST_RATIO_10 = '10'
TEST_RATIO_20 = '20'
TEST_RATIO_30 = '30'
TEST_RATIO_40 = '40'
TEST_RATIO_50 = '50'
TEST_RATIO_60 = '60'
TEST_RATIO_70 = '70'
TEST_RATIO_80 = '80'
TEST_RATIO_90 = '90'
TEST_RATIO_100 = '100'

TEST_RATIOS = [
    TEST_RATIO_10,
    TEST_RATIO_20,
    TEST_RATIO_30,
    TEST_RATIO_40,
    TEST_RATIO_50,
    TEST_RATIO_60,
    TEST_RATIO_70,
    TEST_RATIO_80,
    TEST_RATIO_90,
    TEST_RATIO_100
]

TRIAL_NUMBER = 10

# See https://sashat.me/2017/01/11/list-of-20-simple-distinct-colors/
RED = 'red'
GREEN = 'green'
YELLOW = 'yellow'
BLUE = 'blue'
ORANGE = 'orange'
PURPLE = 'purple'
CYAN = 'cyan'
MAGENTA = 'magenta'
LIME = 'lime'
PINK = 'pink'
TEAL = 'teal'
LAVENDER = 'lavender'
BROWN = 'brown'
BEIGE = 'beige'
MAROON = 'maroon'
MINT = 'mint'
OLIVE = 'olive'
CORAL = 'coral'
NAVY = 'navy'
GREY = 'grey'
WHITE = 'white'
BLACK = 'black'
HEX_COLORS = OrderedDict([
    (RED, '#fc9272'),  # '#fc9272'
    (GREEN, '#addd8e'),  # '#addd8e'
    (YELLOW, '#fed976'),  # '#fed976'
    (BLUE, '#75c4ff'),  # '#75c4ff'
    (ORANGE, '#f58231'),
    (PURPLE, '#911eb4'),
    (CYAN, '#46f0f0'),
    (MAGENTA, '#ff91f7'),
    (LIME, '#d2f53c'),
    (PINK, '#fabebe'),
    (TEAL, '#008080'),
    (LAVENDER, '#e6beff'),
    (BROWN, '#aa6e28'),
    (BEIGE, '#fffac8'),
    (MAROON, '#800000'),
    (MINT, '#aaffc3'),
    (OLIVE, '#808000'),
    (CORAL, '#ffd8b1'),
    (NAVY, '#000080'),
    (GREY, '#808080'),
    (WHITE, '#FFFFFF'),
    (BLACK, '#000000')
])

mean_color = HEX_COLORS[PURPLE]
median_color = HEX_COLORS[BLACK]
mean_line = mlines.Line2D([], [], color=mean_color)
median_line = mlines.Line2D([], [], color=median_color)
arrow_color = HEX_COLORS[GREY]

# Key for saving the optimum values
AVG = 'average'
MED = 'median'
STD = 'standard-deviation'
WIN = 'win'
SUM = 'sum'


def get_best_techniques(dic, prefix_key, fun):
    '''
    Request the dic contains a tuple key like (KEY_WORD, metric_name, technique)
    where the last component must be technique
    '''
    technique_dic = {technique: dic[prefix_key + (technique,)] for technique in TECHNIQUES}
    return [(prefix_key + (technique,)) for technique in get_optimal_keys(technique_dic, fun)]


def get_optimal_keys(dic, fun):
    max_value = fun(dic.values())
    max_keys = [key for key, value in dic.iteritems() if value == max_value]
    return max_keys


def make_legend_arrow(legend, orig_handle, xdescent, ydescent, width, height, fontsize):
    return mpatches.FancyArrow(0, 0.5 * height, width, 0, length_includes_head=True, head_width=0.75 * height)


def avg(l):
    return round(float(sum(l)) / len(l), 1)


def define_macro(key, value):
    return '\\DefMacro{' + str(key) + '}{' + str(value) + '}'


def use_macro(key):
    return '\\UseMacro{' + key + '}'


def bold(s):
    return '\\TTitle{' + s + '}'


def highlight(s):
    return '\\cellcolor{blue!20}' + s


def star(s):
    return '\\starring{}' + s


def format_float(f):
    if isinstance(f, float):
        return '{:.1f}'.format(f)
    return str(f)


def format_thousand(i):
    if i >= 1000:
        return '{:.1f}k'.format(float(i) / 1000)
    return str(i)


def write(content, target_path):
    f = open(target_path, 'w+')
    f.write(content)
    f.truncate()
    f.close()


CWD = path.dirname(path.realpath(__file__))
EXPERIMENT_DIR = path.join(CWD, '../experiments')
PAPER_DIR = path.join(CWD, '../papers/issre20')


def get_real_fault_meta_path_with_test_ratio(meta_dir, faulty_model_name, technique, formula, threshold,
                                             mutationfl_proportion, test_ratio, file_name):
    return get_meta_path(meta_dir, 'real', faulty_model_name, technique, formula, threshold, mutationfl_proportion,
                         test_ratio, file_name)


def get_real_fault_meta_path(meta_dir, faulty_model_name, technique, formula, threshold, mutationfl_proportion,
                             file_name):
    return get_meta_path(meta_dir, 'real', faulty_model_name, technique, formula, threshold, mutationfl_proportion, 100,
                         file_name)


def get_mutant_fault_meta_path(meta_dir, faulty_model_name, technique, formula, threshold, mutationfl_proportion,
                               file_name):
    return get_meta_path(meta_dir, '2nd', faulty_model_name, technique, formula, threshold, mutationfl_proportion, 100,
                         file_name)


def get_meta_path(meta_dir, order, faulty_model_name, technique, formula, threshold, mutationfl_proportion, test_ratio, file_name):
    if technique in (UNSAT_FL, SAT_UNSAT_FL):
        return path.join(meta_dir, technique, order, faulty_model_name, str(test_ratio), file_name)
    elif technique in (COVERAGE_FL, MUTATION_FL):
        return path.join(meta_dir, technique, order, faulty_model_name, formula, str(test_ratio), file_name)
    elif technique == HYBRID_THRESHOLD_FL:
        return path.join(meta_dir, 'hybridfl', order, faulty_model_name, formula, 'threshold', str(threshold),
                         str(test_ratio), file_name)
    elif technique == HYBRID_AVERAGE_FL:
        return path.join(meta_dir, 'hybridfl', order, faulty_model_name, formula, 'average', str(test_ratio),
                         str(mutationfl_proportion), file_name)
    elif technique == ADVANCED_HYBRID_AVERAGE_FL:
        return path.join(meta_dir, 'hybridfl', order, faulty_model_name, formula, 'advanced_average', str(test_ratio),
                         file_name)
