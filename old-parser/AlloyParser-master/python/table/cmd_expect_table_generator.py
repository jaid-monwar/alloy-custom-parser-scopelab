from common import *
import re


def compute_expect_ones_and_zeros(test_path):
    with open(test_path, 'r+') as test_file:
        ones = zeros = 0
        for line in test_file:
            matcher = re.match('^run test.*expect (\\d+)', line)
            if matcher:
                if matcher.group(1) == '0':
                    zeros += 1
                else:
                    ones += 1
        return ones, zeros


def generate_macros(test_dir, number_path):
    # We expect the test directory to contain different split of the tests (10, 20, ... 100).
    content = ''
    for test_split in TEST_SPLITS:
        for model in MODELS:
            test_path = path.join(test_dir, test_split, '{}.als'.format(model))
            ones, zeros = compute_expect_ones_and_zeros(test_path)
            content += define_macro('{}-test-{}-cmd-expect-ones'.format(model, test_split), str(ones)) + '\n'
            content += define_macro('{}-test-{}-cmd-expect-zeros'.format(model, test_split), str(zeros)) + '\n'
    write(content, number_path)


def generate_table(table_path):
    column_num = len(TEST_SPLITS) * 2 + 1
    content = '\\begin{tabular}{' + '|r' * column_num + '|}\n'
    content += '\hline\n'
    content += '\multirow{2}{*}{\TModel} & ' + ' & '.join(
        ['\multicolumn{2}{c|}{' + test_split + '}' for test_split in TEST_SPLITS]) + ' \\\\ \cline{2-' + str(
        column_num) + '}\n'
    content += ' & one & zero' * len(TEST_SPLITS) + ' \\\\ \hline\n'
    for model, model_name in MODEL_NAME_MAPPING.iteritems():
        content += ' & '.join(
            [bold(model_name)]
            + reduce(lambda x, y: x + y, [
                [use_macro('{}-test-{}-cmd-expect-ones'.format(model, test_split)),
                 use_macro('{}-test-{}-cmd-expect-zeros'.format(model, test_split))]
                for test_split in TEST_SPLITS])) + '\\\\ \hline\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    test_dir = path.join(EXPERIMENT_DIR, 'test-suite', 'mutation-based')
    number_path = path.join(PAPER_DIR, 'numbers', 'cmd-expect-numbers.tex')
    table_path = path.join(PAPER_DIR, 'tables', 'cmd-expect-table.tex')
    generate_macros(test_dir, number_path)
    generate_table(table_path)


if __name__ == '__main__':
    main()
