import sys
from os import listdir, remove
from os.path import isfile, join


def remove_unselected_mutants(sample_file, mutant_dir, result_dir):
    def remove_unselected(file_dir, suffix):
        for file_name in listdir(file_dir):
            file_path = join(file_dir, file_name)
            if isfile(file_path):
                if file_name[:-len(suffix)] not in sample_mutants:
                    remove(file_path)

    sample_mutants = set()
    with open(sample_file, 'r+') as f:
        for line in f:
            sample_mutants.add(line.strip()[:-len('.als')])
    remove_unselected(mutant_dir, '.als')
    remove_unselected(result_dir, '.flt')


def main():
    sample_file = sys.argv[1]
    mutant_dir = sys.argv[2]
    result_dir = sys.argv[3]
    remove_unselected_mutants(sample_file, mutant_dir, result_dir)


if __name__ == '__main__':
    main()
