from common import *


def generate_macros(number_path):
    content = ''
    for model_name, display_name in MODEL_NAME_MAPPING.iteritems():
        content += define_macro(model_name, display_name) + '\n'
    total_fault_count = 0
    for faulty_model_name, info in REAL_FAULTS_INFO.iteritems():
        content += define_macro(faulty_model_name, info[NAME]) + '\n'
        content += define_macro(FAULT_COUNT_MACRO_TEMPLATE.format(faulty_model_name), info[FAULT_COUNT]) + '\n'
        total_fault_count += info[FAULT_COUNT]
    content += define_macro(TOTAL_FAULT_COUNT_MACRO_TEMPLATE, total_fault_count) + '\n'
    # for faulty_model_name, info in REAL_FAULTS_NAME_MAPPING.iteritems():
    #     content += define_macro(faulty_model_name, info[CONSTANT_MACRO_NAME]) + '\n'
    #     content += define_macro(REAL_FAULTY_MODEL_NUM.format(faulty_model_name),
    #                             len(info[CONSTANT_REAL_FAULT_NAMES])) + '\n'
    for metric_name, display_name in METRICS_NAME_MAPPING.iteritems():
        content += define_macro(metric_name, display_name) + '\n'
    # Techniques.
    content += define_macro(COVERAGE_FL, 'Co') + '\n'
    content += define_macro(UNSAT_FL, 'Un') + '\n'
    content += define_macro(SAT_UNSAT_FL, 'Su') + '\n'
    content += define_macro(MUTATION_FL, 'Mu') + '\n'
    content += define_macro(HYBRID_THRESHOLD_FL, 'HyT') + '\n'
    content += define_macro(HYBRID_AVERAGE_FL, 'Hy') + '\n'
    content += define_macro(ADVANCED_HYBRID_AVERAGE_FL, 'Ad') + '\n'
    write(content, number_path)


def main():
    number_path = path.join(PAPER_DIR, 'numbers', 'project-number.tex')
    generate_macros(number_path)


if __name__ == '__main__':
    main()
