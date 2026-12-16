from dise.scheduler_experiment import run_experiment


def display_result(result):
    print(f"\nMaximum refinements: {result['max_refinements']}")
    print(f"Scheduler action: {result['action']}")
    print(f"Estimate: {result['estimate']:.8f}")

    print(
        "95% confidence interval: "
        f"[{result['lower_bound']:.8f}, "
        f"{result['upper_bound']:.8f}]"
    )

    print(f"Samples used: {result['sample_count']}")
    print(f"Successful samples: {result['success_count']}")

    print("\nFrontier:")

    for region in result["regions"]:
        print(
            f"Size: {region['size']:5d}, "
            f"Status: {region['status']:8s}, "
            f"Mass: {region['mass']:.6f}, "
            f"Contribution: {region['contribution']:.6f}"
        )


def main():
    sampling_result = run_experiment(max_refinements=2)
    refinement_result = run_experiment(max_refinements=3)

    display_result(sampling_result)
    display_result(refinement_result)


if __name__ == "__main__":
    main()