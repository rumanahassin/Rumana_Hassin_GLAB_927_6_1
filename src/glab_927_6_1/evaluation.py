
"""Comparative evaluation framework for NovaMart order support."""

import json
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from time import sleep

from glab_927_6_1.order_data import ORDER_TEST_CASES
from glab_927_6_1.order_baseline import (
    create_llm,
    create_baseline_chains,
    run_baseline,
)
from glab_927_6_1.order_support import (
    create_enhanced_chains,
    run_enhanced,
)


# ============================================================
# EVALUATION CONFIGURATION
# ============================================================

MODEL_NAME = "openai/gpt-oss-20b"
TEMPERATURE = 0

VERSIONS = {
    "V1": "Reconstructed basic prompts",
    "V2": "Original optimized prompts",
    "V3": "Enhanced hybrid architecture",
}

PLANNED_INVOCATIONS = {
    "V1": 3,
    "V2": 3,
    "V3": 2,
}

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIRECTORY = PROJECT_ROOT / "results"

RESULTS_FILE = RESULTS_DIRECTORY / "order_evaluation.json"

DELAY_BETWEEN_EXPERIMENTS = 3


# ============================================================
# TIMESTAMP
# ============================================================

def utc_timestamp() -> str:
    """Return the current UTC timestamp."""

    return datetime.now(timezone.utc).isoformat()


# ============================================================
# SAVE EXPERIMENTAL RESULTS
# ============================================================

def save_results(evaluation: dict) -> None:
    """Save experimental evidence to a JSON file."""

    RESULTS_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_file = RESULTS_FILE.with_suffix(".json.tmp")

    with temporary_file.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            evaluation,
            file,
            indent=2,
            ensure_ascii=False,
        )

    temporary_file.replace(RESULTS_FILE)


# ============================================================
# INITIALIZE EVALUATION
# ============================================================

def initialize_evaluation() -> dict:
    """Create the experimental results structure."""

    planned_experiments = (
        len(ORDER_TEST_CASES) * len(VERSIONS)
    )

    planned_invocations = (
        len(ORDER_TEST_CASES)
        * sum(PLANNED_INVOCATIONS.values())
    )

    return {
        "metadata": {
            "project": "NovaMart AI Customer Support",
            "assignment": "GLAB 927.6.1",
            "evaluation_started": utc_timestamp(),
            "evaluation_completed": None,
            "model": MODEL_NAME,
            "temperature": TEMPERATURE,
            "versions": VERSIONS,
            "test_scenarios": len(ORDER_TEST_CASES),
            "planned_experiments": planned_experiments,
            "planned_llm_invocations": planned_invocations,
            "delay_between_experiments_seconds": (
                DELAY_BETWEEN_EXPERIMENTS
            ),
            "methodology": [
                "All versions use the same model.",
                "All versions use the same temperature.",
                "All versions receive the same customer queries.",
                "All versions use the same authoritative order records.",
                "V1 reconstructs the basic prompts from the lab.",
                "V2 preserves the original optimized prompts.",
                "V3 uses structured extraction and deterministic retrieval.",
                "Each scenario is executed once per version.",
                "Expected answers are not supplied to the language model.",
                "Response quality requires separate evaluation.",
                "Invocation counts represent completed chain invocations, not underlying HTTP attempts.",
                "Execution timings exclude chain initialization and delays between experiments.",
            ],
        },
        "experiments": [],
        "summary": {},
    }


# ============================================================
# EXECUTE AN INDIVIDUAL EXPERIMENT
# ============================================================

def execute_experiment(
    test_case: dict,
    version: str,
    chains: dict,
) -> dict:
    """Execute one scenario against one workflow version."""

    experiment = {
        "test_id": test_case["test_id"],
        "scenario": test_case["scenario"],
        "version": version,
        "version_description": VERSIONS[version],
        "customer_query": test_case["customer_query"],
        "started_at": utc_timestamp(),
        "expected_results": {
            "order_numbers": test_case[
                "expected_order_numbers"
            ],
            "status": test_case["expected_status"],
            "estimated_delivery": test_case[
                "expected_delivery"
            ],
        },
        "execution_status": "Pending",
        "actual_results": None,
        "error": None,
        "completed_at": None,
    }

    try:

        if version in ("V1", "V2"):

            result = run_baseline(
                chains,
                test_case["customer_query"],
                version,
            )

        elif version == "V3":

            result = run_enhanced(
                chains,
                test_case["customer_query"],
            )

        else:

            raise ValueError(
                "Unsupported evaluation version."
            )

        experiment["actual_results"] = result

        experiment["execution_status"] = "Completed"

    except Exception as error:

        experiment["execution_status"] = "Failed"

        # Record the exception type without exposing
        # potentially sensitive request information.

        experiment["error"] = {
            "type": type(error).__name__,
            "message": (
                "Experiment execution failed. "
                "Inspect the local environment if needed."
            ),
        }

    experiment["completed_at"] = utc_timestamp()

    return experiment


# ============================================================
# GENERATE QUANTITATIVE SUMMARY
# ============================================================

def generate_summary(experiments: list[dict]) -> dict:
    """Summarize execution performance by version."""

    summary = {}

    for version in VERSIONS:

        version_experiments = [
            experiment
            for experiment in experiments
            if experiment["version"] == version
        ]

        successful_experiments = [
            experiment
            for experiment in version_experiments
            if experiment["execution_status"] == "Completed"
        ]

        failed_experiments = [
            experiment
            for experiment in version_experiments
            if experiment["execution_status"] == "Failed"
        ]

        execution_times = [
            experiment["actual_results"][
                "timing_seconds"
            ]["total"]
            for experiment in successful_experiments
        ]

        invocation_count = sum(
            experiment["actual_results"][
                "llm_invocations"
            ]
            for experiment in successful_experiments
        )

        attempted = len(version_experiments)

        completed = len(successful_experiments)

        summary[version] = {
            "description": VERSIONS[version],
            "experiments_attempted": attempted,
            "experiments_completed": completed,
            "experiments_failed": len(failed_experiments),
            "execution_success_rate_percent": (
                round(completed / attempted * 100, 2)
                if attempted
                else None
            ),
            "llm_invocations_in_completed_experiments": (
                invocation_count
            ),
            "average_execution_time_seconds": (
                round(mean(execution_times), 4)
                if execution_times
                else None
            ),
            "median_execution_time_seconds": (
                round(median(execution_times), 4)
                if execution_times
                else None
            ),
            "minimum_execution_time_seconds": (
                min(execution_times)
                if execution_times
                else None
            ),
            "maximum_execution_time_seconds": (
                max(execution_times)
                if execution_times
                else None
            ),
            "total_execution_time_seconds": (
                round(sum(execution_times), 4)
                if execution_times
                else None
            ),
        }

    return summary


# ============================================================
# DISPLAY INDIVIDUAL EXPERIMENT RESULTS
# ============================================================

def display_experiment(experiment: dict) -> None:
    """Display the outcome of an individual experiment."""

    print(
        f"Execution status: "
        f"{experiment['execution_status']}"
    )

    if experiment["execution_status"] == "Completed":

        result = experiment["actual_results"]

        print(
            f"LLM invocations: "
            f"{result['llm_invocations']}"
        )

        print(
            f"Execution time: "
            f"{result['timing_seconds']['total']:.4f} seconds"
        )

    else:

        print(
            f"Error type: "
            f"{experiment['error']['type']}"
        )


# ============================================================
# DISPLAY FINAL SUMMARY
# ============================================================

def display_summary(evaluation: dict) -> None:
    """Display the quantitative evaluation summary."""

    print("\n" + "=" * 70)

    print("NOVAMART COMPARATIVE EVALUATION SUMMARY")

    print("=" * 70)

    for version, summary in evaluation["summary"].items():

        print(f"\n{version}: {summary['description']}")

        print(
            f"Experiments attempted: "
            f"{summary['experiments_attempted']}"
        )

        print(
            f"Experiments completed: "
            f"{summary['experiments_completed']}"
        )

        print(
            f"Experiments failed: "
            f"{summary['experiments_failed']}"
        )

        print(
            f"Execution success rate: "
            f"{summary['execution_success_rate_percent']}%"
        )

        print(
            f"Completed LLM invocations: "
            f"{summary['llm_invocations_in_completed_experiments']}"
        )

        print(
            f"Average execution time: "
            f"{summary['average_execution_time_seconds']} seconds"
        )

        print(
            f"Median execution time: "
            f"{summary['median_execution_time_seconds']} seconds"
        )

        print(
            f"Total execution time: "
            f"{summary['total_execution_time_seconds']} seconds"
        )

    print("\nResults saved to:")

    print(RESULTS_FILE)

    print(
        "\nNote: Successful execution does not establish "
        "response accuracy. Qualitative evaluation is required."
    )


# ============================================================
# RUN COMPLETE COMPARATIVE EVALUATION
# ============================================================

def run_evaluation() -> dict:
    """Execute all scenarios against all workflow versions."""

    if RESULTS_FILE.exists():

        raise FileExistsError(
            "An evaluation results file already exists. "
            "Archive it before starting another evaluation."
        )

    evaluation = initialize_evaluation()

    llm = create_llm()

    workflows = {
        "V1": create_baseline_chains(llm, "V1"),
        "V2": create_baseline_chains(llm, "V2"),
        "V3": create_enhanced_chains(llm),
    }

    total_experiments = evaluation["metadata"][
        "planned_experiments"
    ]

    experiment_number = 0

    save_results(evaluation)

    print("\n" + "=" * 70)

    print("NOVAMART ORDER SUPPORT COMPARATIVE EVALUATION")

    print("=" * 70)

    print(f"Model: {MODEL_NAME}")

    print(f"Temperature: {TEMPERATURE}")

    print(f"Test scenarios: {len(ORDER_TEST_CASES)}")

    print(f"Total experiments: {total_experiments}")

    print(
        f"Planned LLM invocations: "
        f"{evaluation['metadata']['planned_llm_invocations']}"
    )

    for test_case in ORDER_TEST_CASES:

        for version in VERSIONS:

            experiment_number += 1

            print("\n" + "-" * 70)

            print(
                f"Experiment "
                f"{experiment_number}/{total_experiments}"
            )

            print(f"Test ID: {test_case['test_id']}")

            print(f"Scenario: {test_case['scenario']}")

            print(f"Version: {version}")

            experiment = execute_experiment(
                test_case,
                version,
                workflows[version],
            )

            evaluation["experiments"].append(experiment)

            evaluation["summary"] = generate_summary(
                evaluation["experiments"]
            )

            # Preserve evidence after every experiment.

            save_results(evaluation)

            display_experiment(experiment)

            if experiment_number < total_experiments:

                sleep(DELAY_BETWEEN_EXPERIMENTS)

    evaluation["metadata"]["evaluation_completed"] = (
        utc_timestamp()
    )

    evaluation["summary"] = generate_summary(
        evaluation["experiments"]
    )

    save_results(evaluation)

    display_summary(evaluation)

    return evaluation


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

def main() -> None:
    """Run the comparative evaluation application."""

    try:

        run_evaluation()

    except FileExistsError:

        print(
            "An evaluation results file already exists. "
            "Archive it before running another evaluation."
        )

        raise SystemExit(1) from None

    except KeyboardInterrupt:

        print(
            "\nEvaluation interrupted. "
            "Previously saved experiments have been preserved."
        )

        raise SystemExit(130) from None

    except Exception as error:

        print(
            f"Evaluation failed: {type(error).__name__}"
        )

        raise SystemExit(1) from None


if __name__ == "__main__":

    main()
