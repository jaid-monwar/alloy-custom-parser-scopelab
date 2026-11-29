from common import *

TIME_MACRO_TEMPLATE = 'time-mutant-fault-{}-{}'
TIME_AVG_MACRO_TEMPLATE = 'time-mutant-fault-avg-{}'


def collect_data_and_generate_macros(meta_dir_path, number_path):
    def process_file(time_info_path):
        try:
            with open(time_info_path) as f:
                for line in f:
                    matcher = re.match('real\\s+(.*)m(.*)s', line)
                    if matcher:
                        return float(matcher.group(1)) * 60 + float(matcher.group(2))
                print time_info_path + ' does not contain real time.'
        except IOError as e:
            print e

    content = ''
    best_dic = dict()
    data = OrderedDict()
    for technique in TECHNIQUES:
        data[technique] = list()
        for model_name in MODEL_NAME_MAPPING:
            times = list()
            time_dir_path = get_mutant_fault_meta_path(meta_dir_path, model_name, technique, 'ochiai', 0.7, '')
            for file_name in listdir(time_dir_path):
                matcher = re.match('(.*)_(.*)_(\\d+).txt', file_name)
                if matcher:
                    time_info_path = path.join(time_dir_path, file_name)
                    time = process_file(time_info_path)
                    times.append(time)
            avg_time = avg(times)
            best_dic[(model_name, technique)] = avg_time
            data[technique].append(avg_time)
            content += define_macro(TIME_MACRO_TEMPLATE.format(technique, model_name), format_float(avg_time)) + '\n'
    optimum_dic = dict()
    for model_name in MODEL_NAME_MAPPING:
        best_keys = get_best_techniques(best_dic, (model_name,), min)
        for best_key in best_keys:
            optimum_dic[best_key] = best_dic[best_key]
    for technique in TECHNIQUES:
        avg_avg_time = avg(data[technique])
        best_dic[(AVG, technique)] = avg_avg_time
        content += define_macro(TIME_AVG_MACRO_TEMPLATE.format(technique), format_float(avg_avg_time)) + '\n'
    best_keys = get_best_techniques(best_dic, (AVG,), min)
    for best_key in best_keys:
        optimum_dic[best_key] = best_dic[best_key]
    write(content, number_path)
    return optimum_dic


def generate_table(time_table_path, optimum_dic, column_style=('r', 'r')):
    def compute_row(header, model_name=None, group_name=None):
        row = [header]
        for technique in TECHNIQUES:
            if model_name:
                value = '{}'.format(use_macro(TIME_MACRO_TEMPLATE.format(technique, model_name)))
            else:
                value = '{}'.format(use_macro(TIME_AVG_MACRO_TEMPLATE.format(technique)))
            # Enable to allow highlighting
            if (model_name, technique) in optimum_dic:
                pass
                # value = bold(value)
            else:
                if (group_name, technique) in optimum_dic:
                    value = highlight(bold(value))
            row.append(value)
        return row

    first_column_style, normal_column_style = column_style
    technique_size = len(TECHNIQUES)
    content = '\\begin{tabular}{' + first_column_style + '|' + normal_column_style * technique_size + '}\n'
    content += '\hline\n'
    content += '\TModel & ' + ' & '.join([bold(use_macro(technique)) for technique in TECHNIQUES]) + ' \\\\ \hline\n'
    coloring = True
    for model_name in MODEL_NAME_MAPPING:
        color_content = '\\rowcolor{white}\n'
        if coloring:
            color_content = '\\rowcolor{Gray}\n'
        coloring = not coloring
        content += color_content + ' & '.join(compute_row(use_macro(model_name), model_name)) + ' \\\\\n'
    content += '\hline\hline\n'
    content += ' & '.join(compute_row('\TAvgValue', None, AVG)) + ' \\\\ \hline\n'
    content += '\end{tabular}'
    write(content, time_table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    number_path = path.join(PAPER_DIR, 'numbers', 'time-mutant-fault-number.tex')
    table_path = path.join(PAPER_DIR, 'tables', 'time-mutant-fault-table.tex')
    optimum_dic = collect_data_and_generate_macros(meta_dir, number_path)
    generate_table(table_path, optimum_dic, column_style=('R{1.2cm}', 'R{1cm}'))


if __name__ == '__main__':
    main()
