
from dise.adaptive_estimator import adaptive_dise_estimate


def main():
    estimate, results = adaptive_dise_estimate()

    print("Adaptive DiSE-inspired estimate:", estimate)

    print("\nFinal frontier:")

    for result in results:
        print(
            f"Size: {result['size']}, "
            f"Status: {result['status']}, "
            f"Mass: {result['mass']:.6f}, "
            f"Contribution: {result['contribution']:.6f}"
        )


if __name__ == "__main__":
    main()
