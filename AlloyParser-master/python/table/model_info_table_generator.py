from common import *
from cmd_expect_table_generator import compute_expect_ones_and_zeros

AST_NUM = 'ast_num'
FIRST_ORDER_EQUIV_MUTANT_NUM = 'first_order_equiv_mutant_num'
FIRST_ORDER_NON_EQUIV_MUTANT_NUM = 'first_order_non_equiv_mutant_num'
TEST_NUM = 'test_num'
EXPECT_ONES = 'expect_ones'
EXPECT_ZEROS = 'expect_zeros'
SECOND_ORDER_NON_EQUIV_MUTANT_NUM = 'second_order_non_equiv_mutant_num'
SCOPE = 'scope'
SUM = 'sum'
MACRO_TEMPLATE = '{}-{}'


def collect_data_and_generate_macros(meta_dir, gen_dir, test_dir, number_path):
    def sum_data(d, key):
        s = sum([d[model][key] for model in MODEL_NAME_MAPPING])
        return format_thousand(s)

    data = OrderedDict()
    content = ''
    for model_name in MODEL_NAME_MAPPING:
        data[model_name] = OrderedDict()
        # Collect data in ast.num
        ast_num_file = path.join(meta_dir, 'base', model_name, 'ast.num')
        with open(ast_num_file, 'r+') as f:
            ast_num = int(f.read().strip())
            data[model_name][AST_NUM] = ast_num
            content += define_macro(MACRO_TEMPLATE.format(model_name, AST_NUM), str(ast_num)) + '\n'
        # Collect data in mutant_gen.num
        mutant_gen_num_file = path.join(meta_dir, 'base', model_name, 'mutant_gen.num')
        with open(mutant_gen_num_file, 'r+') as f:
            for line in f:
                matcher = re.match('EquivMutantNum:\\s+(\\d+)', line)
                if matcher:
                    value = int(matcher.group(1))
                    data[model_name][FIRST_ORDER_EQUIV_MUTANT_NUM] = value
                    content += \
                        define_macro(MACRO_TEMPLATE.format(model_name, FIRST_ORDER_EQUIV_MUTANT_NUM),
                                     format_thousand(value)) + '\n'
                matcher = re.match('NonEquivMutantNum:\\s+(\\d+)', line)
                if matcher:
                    value = int(matcher.group(1))
                    data[model_name][FIRST_ORDER_NON_EQUIV_MUTANT_NUM] = value
                    content += define_macro(
                        MACRO_TEMPLATE.format(model_name, FIRST_ORDER_NON_EQUIV_MUTANT_NUM),
                        format_thousand(value)) + '\n'
                # matcher = re.match('TestNum:\\s+(\\d+)', line)
                # if matcher:
                #     value = int(matcher.group(1))
                #     data[model_name][TEST_NUM] = value
                #     content += define_macro(MACRO_TEMPLATE.format(model_name, TEST_NUM), format_thousand(value)) + '\n'
        # Collect expect 1s and 0s.
        test_path = path.join(test_dir, '100', '{}.als'.format(model_name))
        ones, zeros = compute_expect_ones_and_zeros(test_path)
        data[model_name][EXPECT_ONES] = ones
        data[model_name][EXPECT_ZEROS] = zeros
        content += define_macro(MACRO_TEMPLATE.format(model_name, EXPECT_ONES), format_thousand(ones)) + '\n'
        content += define_macro(MACRO_TEMPLATE.format(model_name, EXPECT_ZEROS), format_thousand(zeros)) + '\n'
        data[model_name][TEST_NUM] = ones + zeros
        content += define_macro(MACRO_TEMPLATE.format(model_name, TEST_NUM), format_thousand(ones + zeros)) + '\n'
        # Collect number of second order mutants.
        # gen_model_dir = path.join(gen_dir, '2nd', model_name)
        # value = len([file_name for file_name in listdir(gen_model_dir) if path.join(file_name)])
        mutant_num_file = path.join(meta_dir, '2nd', model_name, 'mutant.num')
        with open(mutant_num_file, 'r+') as f:
            for line in f:
                matcher = re.match('2nd:\\s+(\\d+)', line)
                if matcher:
                    value = int(matcher.group(1))
                    data[model_name][SECOND_ORDER_NON_EQUIV_MUTANT_NUM] = value
                    content += define_macro(MACRO_TEMPLATE.format(model_name, SECOND_ORDER_NON_EQUIV_MUTANT_NUM),
                                            format_thousand(value)) + '\n'
        # Collect scopes.
        value = MODEL_SCOPE_MAPPING[model_name]
        data[model_name][SCOPE] = value
        content += define_macro(MACRO_TEMPLATE.format(model_name, SCOPE), format_thousand(value)) + '\n'
    # Calculate sum.
    ast_num_sum = sum_data(data, AST_NUM)
    content += define_macro(MACRO_TEMPLATE.format(AST_NUM, SUM), ast_num_sum) + '\n'
    first_order_mutant_sum = sum_data(data, FIRST_ORDER_NON_EQUIV_MUTANT_NUM)
    content += define_macro(
        MACRO_TEMPLATE.format(FIRST_ORDER_NON_EQUIV_MUTANT_NUM, SUM), first_order_mutant_sum) + '\n'
    test_num_sum = sum_data(data, TEST_NUM)
    content += define_macro(MACRO_TEMPLATE.format(TEST_NUM, SUM), test_num_sum) + '\n'
    expect_ones_sum = sum_data(data, EXPECT_ONES)
    content += define_macro(MACRO_TEMPLATE.format(EXPECT_ONES, SUM), expect_ones_sum) + '\n'
    expect_zeros_sum = sum_data(data, EXPECT_ZEROS)
    content += define_macro(MACRO_TEMPLATE.format(EXPECT_ZEROS, SUM), expect_zeros_sum) + '\n'
    second_order_mutant_sum = sum_data(data, SECOND_ORDER_NON_EQUIV_MUTANT_NUM)
    content += define_macro(
        MACRO_TEMPLATE.format(SECOND_ORDER_NON_EQUIV_MUTANT_NUM, SUM), second_order_mutant_sum) + '\n'
    write(content, number_path)


def generate_table(table_path):
    # Removed '\TSecondMuNum'
    header = ['\TModel', '\TASTNum', '\TFirstMuNum', '\TTestTotalNum', '\TTestExpectOneNum', '\TTestExpectZeroNum',
              '\TScope']
    column_num = len(header)
    content = '\\begin{tabular}{' + '|r' * column_num + '|}\n'
    content += '\hline\n'
    # content += '\TModel & \TLOC & \TASTNum & \TNEqMuNum & \TEqMuNum & \TGenTime \\\\ \hline\n'
    # content += '\TModel & \TLOC & \TASTNum & \TFirstMuNum & \TTestNum & \TSecondMuNum \\\\ \hline\n'
    # Removed ' & \multirow{2}{*}{\TSecondMuNum}'
    content += '\multirow{2}{*}{\TModel} & \multirow{2}{*}{\TASTNum} & \multirow{2}{*}{\TFirstMuNum} & \multicolumn{3}{c|}{\TTestNum} & \multirow{2}{*}{\TScope} \\\\ \cline{4-6}\n'
    content += ' & & & \TTestTotalNum & \TTestExpectOneNum & \TTestExpectZeroNum & \\\\ \hline\n'
    for model_name in MODEL_NAME_MAPPING:
        content += ' & '.join([
            use_macro(model_name),
            use_macro(MACRO_TEMPLATE.format(model_name, AST_NUM)),
            use_macro(MACRO_TEMPLATE.format(model_name, FIRST_ORDER_NON_EQUIV_MUTANT_NUM)),
            use_macro(MACRO_TEMPLATE.format(model_name, TEST_NUM)),
            use_macro(MACRO_TEMPLATE.format(model_name, EXPECT_ONES)),
            use_macro(MACRO_TEMPLATE.format(model_name, EXPECT_ZEROS)),
            # use_macro(MACRO_TEMPLATE.format(model_name, SECOND_ORDER_NON_EQUIV_MUTANT_NUM)),
            use_macro(MACRO_TEMPLATE.format(model_name, SCOPE))
        ]) + '\\\\ \hline\n'
    content += '\TSumValue & ' + ' & '.join([
        use_macro(MACRO_TEMPLATE.format(AST_NUM, SUM)),
        use_macro(MACRO_TEMPLATE.format(FIRST_ORDER_NON_EQUIV_MUTANT_NUM, SUM)),
        use_macro(MACRO_TEMPLATE.format(TEST_NUM, SUM)),
        use_macro(MACRO_TEMPLATE.format(EXPECT_ONES, SUM)),
        use_macro(MACRO_TEMPLATE.format(EXPECT_ZEROS, SUM)),
        # use_macro(MACRO_TEMPLATE.format(SECOND_ORDER_NON_EQUIV_MUTANT_NUM, SUM)),
        '\multicolumn{1}{c}{}'
    ]) + '\\\\ \cline{1-' + str(column_num - 1) + '}\n'
    content += '\end{tabular}'
    write(content, table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    gen_dir = path.join(EXPERIMENT_DIR, 'gen')
    test_dir = path.join(EXPERIMENT_DIR, 'test-suite', 'mutation-based')
    number_path = path.join(PAPER_DIR, 'numbers', 'model-info-number.tex')
    collect_data_and_generate_macros(meta_dir, gen_dir, test_dir, number_path)
    generate_table(path.join(PAPER_DIR, 'tables', 'model-info-table.tex'))


if __name__ == '__main__':
    main()
