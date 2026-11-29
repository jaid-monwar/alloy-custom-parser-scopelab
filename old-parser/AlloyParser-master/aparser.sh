#!/usr/bin/env bash

trap "exit" INT

_APARSER_DIR=$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )

. ${_APARSER_DIR}/projects.sh

# Main functionality

function aparser.build() {
        mvn clean package
}

# Generate mutants and tests from correct models.
function aparser.prepare_mutant_faults() {
        eval $(obj.unpack "${1}"); shift
        local base="base"
        local gen_dir="${GEN_DIR}/${base}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${base}/${obj[model_name]}"
        local meta_dir="${META_DIR}/${base}/${obj[model_name]}"
        rm_and_mkdir "${gen_dir}"
        rm_and_mkdir "${result_dir}"
        rm_and_mkdir "${meta_dir}"
        echo "Running Base Mutant Generator for ${obj[model_name]}."
        { time java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" mualloy.MutantGenerator "${obj[model_path]}" "${obj[correct_model_path]}" "${gen_dir}" "${result_dir}" "${meta_dir}" "${obj[scope]}" ; } &> "${meta_dir}/mutant_gen.time"
}

# Generate higher order (default to 2) mutants from correct models.
function aparser.prepare_higher_order_mutant_faults() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1:-2}"; shift
        local order=$(order.compute "${order_num}")
        local gen_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${order}/${obj[model_name]}"
        local meta_dir="${META_DIR}/${order}/${obj[model_name]}"
        rm_and_mkdir "${gen_dir}"
        rm_and_mkdir "${result_dir}"
        rm_and_mkdir "${meta_dir}"
        echo "Running ${order} order Mutant Generator for ${obj[model_name]}."
        { time java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.himualloy.HigherOrderMutantGenerator "${obj[correct_model_path]}" "${gen_dir}" "${result_dir}" "${order_num}" "${TEST_DIR}/mutation-based/100/${obj[test_name]}.als" ; } &> "${meta_dir}/mutant_gen.time"
}

# Copy real faulty models.
function aparser.prepare_real_faults() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1:-0}"; shift
        local order=$(order.compute "${order_num}")
        local gen_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${order}/${obj[model_name]}"
        rm_and_mkdir "${gen_dir}"
        rm_and_mkdir "${result_dir}"
        echo "Preparing Real Faulty Model ${obj[model_name]}"
        cp "${obj[model_path]}" "${gen_dir}"
}

function aparser.prepare_faults.all() {
        echo "Running Base Mutant Generator for all models."
        model.foreach aparser.prepare_mutant_faults MODELS[@]
}

function aparser.prepare_higher_order_faults.all() {
        echo "Running Higher Order Mutant Generator for all models."
        local order_num="${1:-2}"; shift
        # model.foreach aparser.prepare_higher_order_mutant_faults MODELS[@] "${order_num}"
        model.foreach aparser.prepare_real_faults REAL_FAULTS[@] "0"
        # Serialize real faults to disk.
        java -cp "${JAR_PATHS}" alloyfl.evaluation.RealFaultMarker
}

function aparser.run_mutation_testing() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1:-1}"; shift
        local order=$(order.compute "${order_num}")
        local mutant_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        echo "Running ${order} order Mutation Testing for ${obj[model_name]}."
        java -cp "${JAR_PATHS}" mualloy.MutationTestingRunner "${mutant_dir}" "${TEST_DIR}/mutation-based/100/${obj[test_name]}.als"
}

function aparser.run_mutation_testing.all() {
        echo "Running Mutation Testing for all models."
        local order_num="${1:-1}"; shift
        model.foreach aparser.run_mutation_testing MODELS[@] "${order_num}"
        model.foreach aparser.run_mutation_testing REAL_FAULTS[@] "0"
}

### Coverage FL.
function aparser.run_coveragefl.single() {
        java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.coverage.CoverageBasedFaultLocator "$@"
}

function aparser.run_coveragefl.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local test_dir_path="${1}"; shift
        local test_size="${test_dir_path##*/}"
        local formula="${1}"; shift
        local buggy_model_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${COVERAGE_FL}/${order}/${obj[model_name]}/${formula}/${test_size}"
        rm_and_mkdir "${result_dir}"
        local meta_dir="${META_DIR}/${COVERAGE_FL}/${order}/${obj[model_name]}/${formula}/${test_size}"
        rm_and_mkdir "${meta_dir}"
        local split_file="${META_DIR}/${order}/${obj[model_name]}/${SPLIT_FILE}"
        if [ ! -f ${split_file} ]; then
                return
        fi
        echo "Split file ${SPLIT_FILE}"
        echo "Running CoverageFL for buggy models under ${buggy_model_dir} with ${test_size}% tests for ${formula} formula."
        readarray files < ${split_file}
        for file in "${files[@]}"; do
	        buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
	        echo "Running CoverageFL for ${buggy_model_name}."
                { time aparser.run_coveragefl.single "${buggy_model_dir}/${buggy_model_name}.als" "${test_dir_path}/${obj[test_name]}.als" "${formula}" "${result_dir}" ; } &> "${meta_dir}/${buggy_model_name}.txt"
        done
}

function aparser.run_coveragefl.all() {
        echo "Running CoverageFL for all models."
        local order_num="${1}"; shift
        REMOVE_FLAG=true
        for split_file_name in ${SPLIT_FILES[@]}; do
                SPLIT_FILE="${split_file_name}"
                if [ $RUN_MUTANTS = true ]; then
                        model.foreach aparser.run_coveragefl.multiple MODELS[@] "${order_num}" "$@"
                fi
                model.foreach aparser.run_coveragefl.multiple REAL_FAULTS[@] "0" "$@"
                REMOVE_FLAG=false
        done
}

### Unsatbased FL.
function aparser.run_unsatfl.single() {
        java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.coverage.UnsatBasedFaultLocator "$@"
}

function aparser.run_unsatfl.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local test_dir_path="${1}"; shift
        local test_size="${test_dir_path##*/}"
        local buggy_model_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${UNSAT_FL}/${order}/${obj[model_name]}/${test_size}"
        rm_and_mkdir "${result_dir}"
        local meta_dir="${META_DIR}/${UNSAT_FL}/${order}/${obj[model_name]}/${test_size}"
        rm_and_mkdir "${meta_dir}"
        local split_file="${META_DIR}/${order}/${obj[model_name]}/${SPLIT_FILE}"
        if [ ! -f ${split_file} ]; then
                return
        fi
        echo "Split file ${SPLIT_FILE}"
        echo "Running UnsatFL for buggy models under ${buggy_model_dir} with ${test_size}% tests."
        readarray files < ${split_file}
        for file in "${files[@]}"; do
	        buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
	        echo "Running UnsatFL for ${buggy_model_name}."
                { time aparser.run_unsatfl.single "${buggy_model_dir}/${buggy_model_name}.als" "${test_dir_path}/${obj[test_name]}.als" "${result_dir}" ; } &> "${meta_dir}/${buggy_model_name}.txt"
        done
}

function aparser.run_unsatfl.all() {
        echo "Running UnsatFL for all models."
        local order_num="${1}"; shift
        REMOVE_FLAG=true
        for split_file_name in ${SPLIT_FILES[@]}; do
                SPLIT_FILE="${split_file_name}"
                if [ $RUN_MUTANTS = true ]; then
                        model.foreach aparser.run_unsatfl.multiple MODELS[@] "${order_num}" "$@"
                fi
                model.foreach aparser.run_unsatfl.multiple REAL_FAULTS[@] "0" "$@"
                REMOVE_FLAG=false
        done
}

### SatUnsat FL.
function aparser.run_satunsatfl.single() {
        java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.coverage.SatUnsatBasedFaultLocator "$@"
}

function aparser.run_satunsatfl.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local test_dir_path="${1}"; shift
        local test_size="${test_dir_path##*/}"
        local buggy_model_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${SATUNSAT_FL}/${order}/${obj[model_name]}/${test_size}"
        rm_and_mkdir "${result_dir}"
        local meta_dir="${META_DIR}/${SATUNSAT_FL}/${order}/${obj[model_name]}/${test_size}"
        rm_and_mkdir "${meta_dir}"
        local split_file="${META_DIR}/${order}/${obj[model_name]}/${SPLIT_FILE}"
        if [ ! -f ${split_file} ]; then
                return
        fi
        echo "Split file ${SPLIT_FILE}"
        echo "Running SatUnsatFL for buggy models under ${buggy_model_dir} with ${test_size}% tests."
        readarray files < ${split_file}
        for file in "${files[@]}"; do
	        buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
	        echo "Running SatUnsatFL for ${buggy_model_name}."
                { time aparser.run_satunsatfl.single "${buggy_model_dir}/${buggy_model_name}.als" "${test_dir_path}/${obj[test_name]}.als" "${result_dir}" ; } &> "${meta_dir}/${buggy_model_name}.txt"
        done
}

function aparser.run_satunsatfl.all() {
        echo "Running SatUnsatFL for all models."
        local order_num="${1}"; shift
        REMOVE_FLAG=true
        for split_file_name in ${SPLIT_FILES[@]}; do
                SPLIT_FILE="${split_file_name}"
                if [ $RUN_MUTANTS = true ]; then
                        model.foreach aparser.run_satunsatfl.multiple MODELS[@] "${order_num}" "$@"
                fi
                model.foreach aparser.run_satunsatfl.multiple REAL_FAULTS[@] "0" "$@"
                REMOVE_FLAG=false
        done
}

### Mutation FL.
function aparser.run_mutationfl.single() {
        java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.mutation.MutationFaultLocator "$@"
}

function aparser.run_mutationfl.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local test_dir_path="${1}"; shift
        local test_size="${test_dir_path##*/}"
        local formula="${1}"; shift
        local buggy_model_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${MUTATION_FL}/${order}/${obj[model_name]}/${formula}/${test_size}"
        rm_and_mkdir "${result_dir}"
        local meta_dir="${META_DIR}/${MUTATION_FL}/${order}/${obj[model_name]}/${formula}/${test_size}"
        rm_and_mkdir "${meta_dir}"
        local split_file="${META_DIR}/${order}/${obj[model_name]}/${SPLIT_FILE}"
        if [ ! -f ${split_file} ]; then
                return
        fi
        echo "Split file ${SPLIT_FILE}"
        echo "Running MutationFL for buggy models under ${buggy_model_dir} with ${test_size}% tests for ${formula} formula."
        readarray files < ${split_file}
        for file in "${files[@]}"; do
	        buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
	        echo "Running MutationFL for ${buggy_model_name}."
	        { time aparser.run_mutationfl.single "${buggy_model_dir}/${buggy_model_name}.als" "${test_dir_path}/${obj[test_name]}.als" "${buggy_model_dir}/ORIGINX.als" "${obj[scope]}" "${formula}" "${result_dir}" ; } &> "${meta_dir}/${buggy_model_name}.txt"
        done
}

function aparser.run_mutationfl.all() {
        echo "Running MutationFL for all models."
        local order_num="${1}"; shift
        REMOVE_FLAG=true
        for split_file_name in ${SPLIT_FILES[@]}; do
                SPLIT_FILE="${split_file_name}"
                if [ $RUN_MUTANTS = true ]; then
                        model.foreach aparser.run_mutationfl.multiple MODELS[@] "${order_num}" "$@"
                fi                
                model.foreach aparser.run_mutationfl.multiple REAL_FAULTS[@] "0" "$@"
                REMOVE_FLAG=false
        done
}

### Hybrid FL using threshold.
function aparser.run_hybridfl_threshold.single() {
        java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.hybrid.HybridThresholdFaultLocator "$@"
}

function aparser.run_hybridfl_threshold.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local test_dir_path="${1}"; shift
        local test_size="${test_dir_path##*/}"
        local formula="${1}"; shift
        local threshold="${1}"; shift
        local buggy_model_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${HYBRID_FL}/${order}/${obj[model_name]}/${formula}/${THRESHOLD}/${threshold}/${test_size}"
        rm_and_mkdir "${result_dir}"
        local meta_dir="${META_DIR}/${HYBRID_FL}/${order}/${obj[model_name]}/${formula}/${THRESHOLD}/${threshold}/${test_size}"
        rm_and_mkdir "${meta_dir}"
        local split_file="${META_DIR}/${order}/${obj[model_name]}/${SPLIT_FILE}"
        if [ ! -f ${split_file} ]; then
                return
        fi
        echo "Split file ${SPLIT_FILE}"
        echo "Running Hybridfl Threshold for buggy models under ${buggy_model_dir} with ${test_size}% tests for ${formula} formula and ${threshold} threshold."
        readarray files < ${split_file}
        for file in "${files[@]}"; do
	        buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
	        echo "Running Hybridfl Threshold for ${buggy_model_name}."
	        { time aparser.run_hybridfl_threshold.single "${buggy_model_dir}/${buggy_model_name}.als" "${test_dir_path}/${obj[test_name]}.als" "${obj[scope]}" "${formula}" "${threshold}" "${result_dir}" ; } &> "${meta_dir}/${buggy_model_name}.txt"
        done
}

function aparser.run_hybridfl_threshold.all() {
        echo "Running Hybridfl Threshold for all models."
        local order_num="${1}"; shift
        REMOVE_FLAG=true
        for split_file_name in ${SPLIT_FILES[@]}; do
                SPLIT_FILE="${split_file_name}"
                if [ $RUN_MUTANTS = true ]; then
                        model.foreach aparser.run_hybridfl_threshold.multiple MODELS[@] "${order_num}" "$@"
                fi
                model.foreach aparser.run_hybridfl_threshold.multiple REAL_FAULTS[@] "0" "$@"
                REMOVE_FLAG=false
        done
}

### Hybrid FL using average score of SBFL and MBFL.
function aparser.run_hybridfl_average.single() {
        java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.hybrid.HybridAverageFaultLocator "$@"
}

function aparser.run_hybridfl_average.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local test_dir_path="${1}"; shift
        # We only use mutation-based test suite
        local test_size="${test_dir_path##*mutation-based/}"
        local test_size=$(echo ${test_size/\//_})
        local formula="${1}"; shift
        local mutationfl_proportion="${1}"; shift
        local buggy_model_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${HYBRID_FL}/${order}/${obj[model_name]}/${formula}/${AVERAGE}/${test_size}/${mutationfl_proportion}"
        rm_and_mkdir "${result_dir}"
        local meta_dir="${META_DIR}/${HYBRID_FL}/${order}/${obj[model_name]}/${formula}/${AVERAGE}/${test_size}/${mutationfl_proportion}"
        rm_and_mkdir "${meta_dir}"
        local split_file="${META_DIR}/${order}/${obj[model_name]}/${SPLIT_FILE}"
        if [ ! -f ${split_file} ]; then
                return
        fi
        echo "Split file ${SPLIT_FILE}"
        echo "Running Hybridf Average for buggy models under ${buggy_model_dir} with ${test_size}% tests for ${formula} formula and mutationfl proportion ${mutationfl_proportion}."
        readarray files < ${split_file}
        for file in "${files[@]}"; do
	        buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
	        echo "Running Hybridfl Average for ${buggy_model_name}."
	        { time aparser.run_hybridfl_average.single "${buggy_model_dir}/${buggy_model_name}.als" "${test_dir_path}/${obj[test_name]}.als" "${obj[scope]}" "${formula}" "${result_dir}" "${mutationfl_proportion}" ; } &> "${meta_dir}/${buggy_model_name}.txt"
        done
}

function aparser.run_hybridfl_average.all() {
        echo "Running Hybridfl_Average for all models."
        local order_num="${1}"; shift
        REMOVE_FLAG=true
        for split_file_name in ${SPLIT_FILES[@]}; do
                SPLIT_FILE="${split_file_name}"
                if [ $RUN_MUTANTS = true ]; then
                        model.foreach aparser.run_hybridfl_average.multiple MODELS[@] "${order_num}" "$@"
                fi
                model.foreach aparser.run_hybridfl_average.multiple REAL_FAULTS[@] "0" "$@"
                REMOVE_FLAG=false
        done
}

### Advanced Hybrid FL using average score of CoverageFL, SatUnsatFL and MutationFL.
function aparser.run_advanced_hybridfl_average.single() {
        java -Djava.library.path="${_APARSER_DIR}/sat-solvers" -cp "${JAR_PATHS}" alloyfl.hybrid.AdvancedHybridAverageFaultLocator "$@"
}

function aparser.run_advanced_hybridfl_average.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local test_dir_path="${1}"; shift
        local test_size="${test_dir_path##*/}"
        local formula="${1}"; shift
        local buggy_model_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${HYBRID_FL}/${order}/${obj[model_name]}/${formula}/${ADVANCED_AVERAGE}/${test_size}"
        rm_and_mkdir "${result_dir}"
        local meta_dir="${META_DIR}/${HYBRID_FL}/${order}/${obj[model_name]}/${formula}/${ADVANCED_AVERAGE}/${test_size}"
        rm_and_mkdir "${meta_dir}"
        local split_file="${META_DIR}/${order}/${obj[model_name]}/${SPLIT_FILE}"
        if [ ! -f ${split_file} ]; then
                return
        fi
        echo "Split file ${SPLIT_FILE}"
        echo "Running Advanced Hybridf Average for buggy models under ${buggy_model_dir} with ${test_size}% tests for ${formula} formula."
        readarray files < ${split_file}
        for file in "${files[@]}"; do
	        buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
	        echo "Running Advanced Hybridfl Average for ${buggy_model_name}."
	        { time aparser.run_advanced_hybridfl_average.single "${buggy_model_dir}/${buggy_model_name}.als" "${test_dir_path}/${obj[test_name]}.als" "${obj[scope]}" "${formula}" "${result_dir}" ; } &> "${meta_dir}/${buggy_model_name}.txt"
        done
}

function aparser.run_advanced_hybridfl_average.all() {
        echo "Running Advanced Hybridfl Average for all models."
        local order_num="${1}"; shift
        REMOVE_FLAG=true
        for split_file_name in ${SPLIT_FILES[@]}; do
                SPLIT_FILE="${split_file_name}"
                if [ $RUN_MUTANTS = true ]; then
                        model.foreach aparser.run_advanced_hybridfl_average.multiple MODELS[@] "${order_num}" "$@"
                fi
                model.foreach aparser.run_advanced_hybridfl_average.multiple REAL_FAULTS[@] "0" "$@"
                REMOVE_FLAG=false
        done
}

### Compute effectiveness.

function aparser.compute_effectiveness.single() {
        local fault_file="${1}"; shift
        local fault_list_file="${1}"; shift
        java -cp "${JAR_PATHS}" alloyfl.metrics.EffectivenessReporter "${fault_file}" "${fault_list_file}"
}

function aparser.compute_effectiveness.multiple() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local technique="${1}"; shift
        local fl_suffix="${1}"; shift
        local fl_result_dir="${RESULT_DIR}/${technique}/${order}/${obj[model_name]}/${fl_suffix}"
        local fl_meta_dir="${META_DIR}/${technique}/${order}/${obj[model_name]}/${fl_suffix}"
        rm -f "${fl_meta_dir}/eff.info"
        echo "Running Effectiveness Reporter for ${technique} with model ${obj[model_name]} and save result to ${fl_meta_dir}/eff.info"
        readarray files < "${META_DIR}/${order}/${obj[model_name]}/sample-${SAMPLE_SIZE}.txt"
        for file in "${files[@]}"; do
                buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
                ranked_list_file="${fl_result_dir}/${buggy_model_name}.lst"
                if [ ! -f ${ranked_list_file} ]; then
                        echo "${ranked_list_file} does not exist!"
                        continue
                fi
	        echo "Running Effectiveness Reporter for Buggy Model: ${buggy_model_name}"
                # FL.
                echo "Buggy Model: ${buggy_model_name}" >> "${fl_meta_dir}/eff.info"
	        aparser.compute_effectiveness.single "${RESULT_DIR}/${order}/${obj[model_name]}/${buggy_model_name}.flt" "${ranked_list_file}" &>> "${fl_meta_dir}/eff.info"
        done
}

function aparser.compute_coveragefl_effectiveness.all() {
        echo "Running Effectiveness Reporter for ${COVERAGE_FL} with All Buggy Models"
        local order_num="${1}"; shift
        local test_size="${1}"; shift
        local formula="${1}"; shift
        if [ $RUN_MUTANTS = true ]; then
                model.foreach aparser.compute_effectiveness.multiple MODELS[@] "${order_num}" "${COVERAGE_FL}" "${formula}/${test_size}"
        fi
        model.foreach aparser.compute_effectiveness.multiple REAL_FAULTS[@] "0" "${COVERAGE_FL}" "${formula}/${test_size}"
}

function aparser.compute_unsatfl_effectiveness.all() {
        echo "Running Effectiveness Reporter for ${UNSAT_FL} with All Buggy Models"
        local order_num="${1}"; shift
        local test_size="${1}"; shift
        if [ $RUN_MUTANTS = true ]; then
                model.foreach aparser.compute_effectiveness.multiple MODELS[@] "${order_num}" "${UNSAT_FL}" "${test_size}"
        fi
        model.foreach aparser.compute_effectiveness.multiple REAL_FAULTS[@] "0" "${UNSAT_FL}" "${test_size}"
}

function aparser.compute_satunsatfl_effectiveness.all() {
        echo "Running Effectiveness Reporter for ${SATUNSAT_FL} with All Buggy Models"
        local order_num="${1}"; shift
        local test_size="${1}"; shift
        if [ $RUN_MUTANTS = true ]; then
                model.foreach aparser.compute_effectiveness.multiple MODELS[@] "${order_num}" "${SATUNSAT_FL}" "${test_size}"
        fi
        model.foreach aparser.compute_effectiveness.multiple REAL_FAULTS[@] "0" "${SATUNSAT_FL}" "${test_size}"
}

function aparser.compute_mutationfl_effectiveness.all() {
        echo "Running Effectiveness Reporter for ${MUTATION_FL} with All Buggy Models"
        local order_num="${1}"; shift
        local test_size="${1}"; shift
        local formula="${1}"; shift
        if [ $RUN_MUTANTS = true ]; then
                model.foreach aparser.compute_effectiveness.multiple MODELS[@] "${order_num}" "${MUTATION_FL}" "${formula}/${test_size}"
        fi
        model.foreach aparser.compute_effectiveness.multiple REAL_FAULTS[@] "0" "${MUTATION_FL}" "${formula}/${test_size}"
}

function aparser.compute_hybridfl_threshold_effectiveness.all() {
        echo "Running Effectiveness Reporter for ${HYBRID_FL} Threshold with All Buggy Models"
        local order_num="${1}"; shift
        local test_size="${1}"; shift
        local formula="${1}"; shift
        local threshold="${1}"; shift
        if [ $RUN_MUTANTS = true ]; then
                model.foreach aparser.compute_effectiveness.multiple MODELS[@] "${order_num}" "${HYBRID_FL}" "${formula}/${THRESHOLD}/${threshold}/${test_size}"
        fi
        model.foreach aparser.compute_effectiveness.multiple REAL_FAULTS[@] "0" "${HYBRID_FL}" "${formula}/${THRESHOLD}/${threshold}/${test_size}"
}

function aparser.compute_hybridfl_average_effectiveness.all() {
        echo "Running Effectiveness Reporter for ${HYBRID_FL} Average with All Buggy Models"
        local order_num="${1}"; shift
        local test_size="${1}"; shift
        local formula="${1}"; shift
        local mutationfl_proportion="${1}"; shift
        if [ $RUN_MUTANTS = true ]; then
                model.foreach aparser.compute_effectiveness.multiple MODELS[@] "${order_num}" "${HYBRID_FL}" "${formula}/${AVERAGE}/${test_size}/${mutationfl_proportion}"
        fi
        model.foreach aparser.compute_effectiveness.multiple REAL_FAULTS[@] "0" "${HYBRID_FL}" "${formula}/${AVERAGE}/${test_size}/${mutationfl_proportion}"
}

function aparser.compute_advanced_hybridfl_average_effectiveness.all() {
        echo "Running Effectiveness Reporter for Advanced ${HYBRID_FL} Average with All Buggy Models"
        local order_num="${1}"; shift
        local test_size="${1}"; shift
        local formula="${1}"; shift
        if [ $RUN_MUTANTS = true ]; then
                model.foreach aparser.compute_effectiveness.multiple MODELS[@] "${order_num}" "${HYBRID_FL}" "${formula}/${ADVANCED_AVERAGE}/${test_size}"
        fi
        model.foreach aparser.compute_effectiveness.multiple REAL_FAULTS[@] "0" "${HYBRID_FL}" "${formula}/${ADVANCED_AVERAGE}/${test_size}"
}

# function aparser.compute_fault_ranking.single() {
#     local fault_file="${1}"; shift
#     local fault_ranking_file="${1}"; shift
#     java -cp "${JAR_PATHS}" mutationfl.RankReporter "${fault_file}" "${fault_ranking_file}"
# }

# function aparser.compute_fault_ranking.multiple() {
#     eval $(obj.unpack "${1}"); shift
#     local result_file_dir="${RESULT_DIR}/${obj[model_name]}"
#     rm -f "${result_file_dir}/rank.info"
#     echo "Running Fault Reporter for ${obj[model_name]}"
#     files=("${result_file_dir}"/*)
#     for file in "${files[@]}"; do
# 	if [ "${file##*.}" == "flt" ]; then
# 	    buggy_model_name=$(echo "${file##*/}" | cut -f1 -d'.')
# 	    echo "Running Rank Reporter for Buggy Model: ${buggy_model_name}" | tee -a "${result_file_dir}/rank.info"
# 	    aparser.compute_fault_ranking.single "${result_file_dir}/${buggy_model_name}.flt" "${result_file_dir}/${buggy_model_name}.ranklist" &>> "${result_file_dir}/rank.info"
# 	fi
#     done
# }

# function aparser.compute_fault_ranking.all() {
#     model.foreach aparser.compute_fault_ranking.multiple MODELS[@]
# }

# Evaluation purpose only

function aparser.split_tests() {
        eval $(obj.unpack "${1}"); shift
        local sample_ratio="${1}"; shift
        local trial_id="${1}"; shift
        local seed="${1}"; shift
        local target_dir="${TEST_DIR}/mutation-based/${sample_ratio}/${trial_id}"
        mkdir -p "${target_dir}"
        java -cp "${JAR_PATHS}" alloyfl.evaluation.TestSampler "${TEST_DIR}/mutation-based/100/${obj[test_name]}.als" "${sample_ratio}" "${seed}" > "${target_dir}/${obj[model_name]}.als"
}

function aparser.split_tests.all() {
        local sample_ratios=( "10" "20" "30" "40" "50" "60" "70" "80" "90" )
        for trial_id in {1..10}; do
                seed=$(date +%s%N)
                for sample_ratio in "${sample_ratios[@]}"; do
                        rm -rf "${TEST_DIR}/mutation-based/${sample_ratio}/${trial_id}"
	                model.foreach aparser.split_tests MODELS[@] "${sample_ratio}" "${trial_id}" "${seed}"
                done
        done
}

function aparser.sample_mutants() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local sample_size="${1}"; shift
        local mutant_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local meta_dir="${META_DIR}/${order}/${obj[model_name]}"
        mkdir -p "${meta_dir}"
        java -cp "${JAR_PATHS}" alloyfl.evaluation.MutantSampler "${mutant_dir}" "${sample_size}" > "${meta_dir}/sample-${sample_size}${SPLIT_SUFFIX}"
}

# Sample second order mutants to 500 by default.
function aparser.sample_mutants.all() {
        local order_num="${1:-2}"; shift
        model.foreach aparser.sample_mutants MODELS[@] "${order_num}" "${SAMPLE_SIZE}"
        model.foreach aparser.sample_mutants REAL_FAULTS[@] "0" "${SAMPLE_SIZE}"
}

function aparser.remove_unselected_mutants() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local sample_size="${1}"; shift
        local meta_dir="${META_DIR}/${order}/${obj[model_name]}"
        local mutant_dir="${GEN_DIR}/${order}/${obj[model_name]}"
        local result_dir="${RESULT_DIR}/${order}/${obj[model_name]}"
        # Before we remove the unselected files, we want to save the number of generated mutants.
        echo "${order}: $(find ${mutant_dir} -type f | wc -l | xargs)" &> "${META_DIR}/${order}/${obj[model_name]}/mutant.num"
        python python/util/remove_unselected_mutants.py "${meta_dir}/sample-${sample_size}${SPLIT_SUFFIX}" "${mutant_dir}" "${result_dir}"
}

# Remove models that are not selected.
function aparser.remove_unselected_mutants.all() {
        local order_num="${1:-2}"; shift
        model.foreach aparser.remove_unselected_mutants MODELS[@] "${order_num}" "${SAMPLE_SIZE}"
}

function aparser.split_samples() {
        eval $(obj.unpack "${1}"); shift
        local order_num="${1}"; shift
        local order=$(order.compute "${order_num}")
        local sample_size="${1}"; shift
        local split_size="${1}"; shift
        local meta_dir="${META_DIR}/${order}/${obj[model_name]}"
        local sample_file="${meta_dir}/sample-${sample_size}${SPLIT_SUFFIX}"
        split -dl "${split_size}" --additional-suffix="${SPLIT_SUFFIX}" "${sample_file}" "${meta_dir}/${SPLIT_PREFIX}"
}

function aparser.split_samples.all() {
        local order_num="${1:-2}"; shift
        local sample_size="${1:-500}"; shift
        local split_size="${1:-50}"; shift
        model.foreach aparser.split_samples MODELS[@] "${order_num}" "${sample_size}" "${split_size}"
        model.foreach aparser.split_samples REAL_FAULTS[@] "0" "${sample_size}" "${split_size}"
}

function aparser.compute.LOC() {
        eval $(obj.unpack "${1}"); shift
        echo "\DefMacro{${obj[model_name]}_LOC}{"$(wc -l ${obj[model_path]} | xargs | cut -f1 -d' ')"}"
}

function aparser.compute.ASTNum() {
        eval $(obj.unpack "${1}"); shift
        local ast_num=$(java -cp "${JAR_PATHS}" alloyfl.evaluation.ASTNodeCounter "${obj[model_path]}")
        echo "${ast_num}" > "${META_DIR}/base/${obj[model_name]}/ast.num"
        echo "\DefMacro{${obj[model_name]}_AST_NUM}{${ast_num}}"
}

function aparser.compute.MutantNum() {
        eval $(obj.unpack "${1}"); shift
        local first_order="base"
        local second_order=$(order.compute "2")
        # We only consider non-equivalent mutants.
        while IFS='' read -r line || [[ -n "$line" ]]; do
                echo "\DefMacro{${obj[model_name]}_FirstOrder${line%:*}}{${line#* }}"
        done < "${META_DIR}/${first_order}/${obj[model_name]}/mutant_gen.num"
        # We consider higher order mutants that can be killed by tests generated from creating first order mutants as higher order mutants.
        echo "\DefMacro{${obj[model_name]}_SecondOrderMutantNum}{$(find ${GEN_DIR}/${second_order}/${obj[model_name]} -name "*.als" | wc -l | xargs)}"
}

# function aparser.compute.GenTime() {
#     eval $(obj.unpack "${1}"); shift
#     t=$(cat "${RESULT_DIR}/${obj[model_name]}/mutant_gen.time" | grep "real" | sed -e "s/real[[:space:]]*//g")
#     m=$(echo "${t}" | cut -f1 -d'm')
#     s=$(echo "${t}" | cut -f2 -d'm' | cut -f1 -d'.')
#     echo "\DefMacro{${obj[model_name]}_GEN_TIME}{"$(( m * 60 + s ))"}"
# }

function aparser.collect_basic_model_info.all() {
        local tex="${PAPER_DIR}/numbers/models-info.tex"
        echo "% LOC" > "${tex}"
        model.foreach aparser.compute.LOC MODELS[@] >> "${tex}"
        echo "% AST Number" >> "${tex}"
        model.foreach aparser.compute.ASTNum MODELS[@] >> "${tex}"
        # model.foreach aparser.compute.ASTNum REAL_FAULTS[@] > /dev/null
        echo "% Mutant Number" >> "${tex}"
        model.foreach aparser.compute.MutantNum MODELS[@] >> "${tex}"
        # echo "% Mutant Generation Time" >> "${tex}"
        # model.foreach aparser.compute.GenTime MODELS[@] >> "${tex}"
}

function order.compute() {
        local order="${1}"; shift
        case ${order} in
	        0)
	                # Reserved for real faults.
	                echo "real";;
	        1)
	                echo "1st";;
	        2)
	                echo "2nd";;
	        3)
	                echo "3rd";;
	        *)
	                echo "${order}th";;
        esac
}

function model.foreach() {
        local fun="${1}"; shift
        declare -a array=("${!1}"); shift
        for model in ${array[@]}; do
	        ${fun} "$(declare -p ${model})" "$@"
        done
}

function obj.unpack() {
        local aa="${1}"; shift
        echo "declare -A obj="${aa#*=}
}

function rm_and_mkdir() {
        local dir_path="${1}";
        if [ $REMOVE_FLAG = true ]; then
                rm -rf ${dir_path} > /dev/null
                mkdir -p ${dir_path}
        fi
}

# ----------
# Main.

case $1 in
        # Build project.
        --build) shift;
	        aparser.build "$@";;
        # Run the default mutant generator and generate tests.
        --mualloy) shift;
                model="${1}"; shift
	        aparser.prepare_mutant_faults "$(declare -p ${model})" "$@";;
        --mualloy-all) shift;
	        aparser.prepare_faults.all "$@";;
        # Run higher order mutant generator.
        --mualloy-higher) shift;
	        model="${1}"; shift
	        aparser.prepare_higher_order_mutant_faults "$(declare -p ${model})" "$@";;
        --mualloy-higher-all) shift;
	        aparser.prepare_higher_order_faults.all "$@";;
        # Run mutation testing.
        --mutation-test) shift;
	        model="${1}"; shift
	        aparser.run_mutation_testing "$(declare -p ${model})" "$@";;
        --mutation-test-all) shift;
	        aparser.run_mutation_testing.all "$@";;
        ### Run AlloyFL
        ### E.g. ./aparser.sh --advanced-hybridfl-average-all 2 experiments/test-suite/mutation-based/100 ochiai
        # CoverageFL.
        --coveragefl-all) shift;
                aparser.run_coveragefl.all "$@";;
        # UnsatFL.
        --unsatfl-all) shift;
                aparser.run_unsatfl.all "$@";;
        # SatUnsatFL.
        --satunsatfl-all) shift;
                aparser.run_satunsatfl.all "$@";;
        # MutationFL.
        --mutationfl-all) shift;
                aparser.run_mutationfl.all "$@";;
        # Hybridfl Threshold.
        --hybridfl-threshold-all) shift;
                aparser.run_hybridfl_threshold.all "$@";;
        # Hybridfl Average.
        --hybridfl-average-all) shift;
                aparser.run_hybridfl_average.all "$@";;
        # Advanced Hybridfl Average.
        --advanced-hybridfl-average-all) shift;
                aparser.run_advanced_hybridfl_average.all "$@";;
        ### Report AlloyFL results
        ### E.g. ./aparser.sh --report-advanced-hybridfl-average-all 2 100 ochiai
        # Report coveragefl.
        --report-coveragefl-all) shift;
	        aparser.compute_coveragefl_effectiveness.all "$@";;
        # Report unsatfl.
        --report-unsatfl-all) shift;
	        aparser.compute_unsatfl_effectiveness.all "$@";;
        # Report satunsatfl.
        --report-satunsatfl-all) shift;
	        aparser.compute_satunsatfl_effectiveness.all "$@";;
        # Report mutationfl.
        --report-mutationfl-all) shift;
	        aparser.compute_mutationfl_effectiveness.all "$@";;
        # Report hybridfl threshold.
        --report-hybridfl-threshold-all) shift;
	        aparser.compute_hybridfl_threshold_effectiveness.all "$@";;
        # Report hybridfl average.
        --report-hybridfl-average-all) shift;
	        aparser.compute_hybridfl_average_effectiveness.all "$@";;
        # Report advanced hybridfl average.
        --report-advanced-hybridfl-average-all) shift;
	        aparser.compute_advanced_hybridfl_average_effectiveness.all "$@";;
        # Split AUnit tests.
        --split-tests) shift;
	        aparser.split_tests.all "$@";;
        # Sample mutants.
        --sample-mutants) shift;
	        aparser.sample_mutants.all "$@";;
        # Remove unselected mutants.
        --remove-mutants) shift;
                aparser.remove_unselected_mutants.all "$@";;
        # Split sampled mutants.  Must be called after sampling mutants.
        --split-mutants) shift;
                aparser.split_samples.all "$@";;
        # Compute model information.
        --collect-model-info) shift;
	        aparser.collect_basic_model_info.all "$@";;
        *)
	        echo "ERROR: Incorrect arguments: $@"
	        exit 1;;
esac

cd $_APARSER_DIR
