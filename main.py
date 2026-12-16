from dise.symbolic_experiment import run_experiment


def display_result(result):
    print("\n" + "=" * 55)
    print(f"Maximum refinements: {result['max_refinements']}")
    print(f"Scheduler action: {result['action']}")

    print(f"\nEstimated reliability: {result['estimate']:.8f}")

    print(
        "Confidence interval: "
        f"[{result['lower_bound']:.8f}, "
        f"{result['upper_bound']:.8f}]"
    )

    print(f"\nSamples used: {result['sample_count']}")
    print(f"Successful samples: {result['success_count']}")

    print("\nFinal frontier:")
    print("-" * 55)

    for index, region in enumerate(result["regions"], start=1):
        print(
            f"Region {index}: "
            f"Size = {region['size']:5d}, "
            f"Status = {region['status']:8s}, "
            f"Mass = {region['mass']:.6f}, "
            f"Contribution = {region['contribution']:.6f}"
        )

    print("=" * 55)


def main():
    # Experiment 1: Allow only two refinements.
    # The remaining open region must be sampled.
    sampling_result = run_experiment(
        max_refinements=2,
        num_samples=100_000,
        seed=42
    )

    # Experiment 2: Allow three refinements.
    # The remaining open region can be classified symbolically.
    refinement_result = run_experiment(
        max_refinements=3,
        num_samples=100_000,
        seed=42
    )

    print("\nEXPERIMENT 1: SAMPLING")
    display_result(sampling_result)

    print("\nEXPERIMENT 2: SYMBOLIC REFINEMENT")
    display_result(refinement_result)


if __name__ == "__main__":
    main()