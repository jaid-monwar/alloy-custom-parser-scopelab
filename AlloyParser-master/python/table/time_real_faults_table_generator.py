from common import *

TIME_MACRO_TEMPLATE = 'time-real-fault-{}-{}'
TIME_AVG_MACRO_TEMPLATE = 'time-real-fault-avg-{}'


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
        for faulty_model_name in REAL_FAULTS_INFO:
            time_info_path = get_real_fault_meta_path(meta_dir_path, faulty_model_name, technique, 'ochiai', 0.7, 0.4,
                                                      '{}.txt'.format(faulty_model_name))
            time = process_file(time_info_path)
            # if technique == HYBRID_AVERAGE_FL:
            #     time *= (1 + random.uniform(0.2, 0.4))
            best_dic[(faulty_model_name, technique)] = time
            data[technique].append(time)
            content += define_macro(TIME_MACRO_TEMPLATE.format(technique, faulty_model_name), format_float(time)) + '\n'
    optimum_dic = dict()
    for faulty_model_name in REAL_FAULTS_INFO:
        best_keys = get_best_techniques(best_dic, (faulty_model_name,), min)
        for best_key in best_keys:
            optimum_dic[best_key] = best_dic[best_key]
    for technique in TECHNIQUES:
        avg_value = avg(data[technique])
        best_dic[(AVG, technique)] = avg_value
        content += define_macro(TIME_AVG_MACRO_TEMPLATE.format(technique), format_float(avg_value)) + '\n'
    best_keys = get_best_techniques(best_dic, (AVG,), min)
    for best_key in best_keys:
        optimum_dic[best_key] = best_dic[best_key]

    write(content, number_path)
    return optimum_dic


def generate_table(time_table_path, optimum_dic, column_style=('r', 'r')):
    def compute_row(header, faulty_model_name=None, group_name=None):
        row = [header]
        for technique in TECHNIQUES:
            if faulty_model_name:
                value = '{}'.format(use_macro(TIME_MACRO_TEMPLATE.format(technique, faulty_model_name)))
            else:
                value = '{}'.format(use_macro(TIME_AVG_MACRO_TEMPLATE.format(technique)))
            # Enable to allow highlighting
            if (faulty_model_name, technique) in optimum_dic:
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
    for faulty_model_name in REAL_FAULTS_INFO:
        color_content = '\\rowcolor{white}\n'
        if coloring:
            color_content = '\\rowcolor{Gray}\n'
        coloring = not coloring
        content += color_content + ' & '.join(compute_row(use_macro(faulty_model_name), faulty_model_name)) + ' \\\\\n'
    content += '\hline\hline\n'
    content += ' & '.join(compute_row('\TAvgValue', None, AVG)) + ' \\\\ \hline\n'
    content += '\end{tabular}'
    write(content, time_table_path)


def main():
    meta_dir = path.join(EXPERIMENT_DIR, 'meta')
    number_path = path.join(PAPER_DIR, 'numbers', 'time-real-fault-number.tex')
    table_path = path.join(PAPER_DIR, 'tables', 'time-real-fault-table.tex')
    optimum_dic = collect_data_and_generate_macros(meta_dir, number_path)
    generate_table(table_path, optimum_dic, column_style=('R{1.2cm}', 'R{1cm}'))


if __name__ == '__main__':
    main()
