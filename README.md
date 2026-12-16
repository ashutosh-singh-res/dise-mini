# DiSE-Inspired Reliability Estimator

A small educational Python implementation inspired by the ideas in *How Often Does Your Program Fail?* by Arnab Ray and Aalok Thakkar.

The project estimates the reliability of a program over a finite, uniformly distributed integer input domain. It combines symbolic classification, region refinement, Monte Carlo sampling, and statistical confidence bounds.

**This is an educational prototype, not a reproduction of the complete DiSE research implementation.**

## 1. Problem Definition

Consider a program \($P$\), an input domain \($D$\), and a Boolean correctness property \($\phi$\).

We want to estimate:

$$
\mu = \Pr_{X \sim D}[\phi(P(X))=1].
$$

In this project, the input domain is:

$$
D = \{1,2,\ldots,9999\}.
$$

The example program is a simple coin machine. Its correctness property is true when the program returns 1.

The exact reliability is:

$$
\mu = \frac{99}{9999}
\approx 0.00990099.
$$

## 2. Main Ideas

### Region partitioning

The input domain is divided into smaller regions.

Each region can have one of three statuses:

- `CLOSED_T`: The property is true for every input in the region.
- `CLOSED_F`: The property is false for every input in the region.
- `OPEN`: The property is not yet established to be constant.

### Symbolic classification

The project uses Z3 to determine whether a region contains:
- An input satisfying the correctness property.
- An input violating the correctness property.

A region is classified as closed true or closed false when one of these possibilities is ruled out.

### Sampling

If a region remains open, the implementation samples uniformly from its satisfying integer values.

The sample mean estimates the conditional reliability within that region.

### Confidence bounds

Hoeffding's inequality provides confidence bounds for the conditional reliability estimate.

When multiple open regions are sampled, the total failure probability is divided among them using a Bonferroni allocation.

### Refinement scheduling

A simple refinement-budget policy determines whether to split regions further or sample unresolved regions.

## 3. Project Structure

```text
dise-mini/
│
├── dise/
│   ├── __init__.py
│   ├── programs.py
│   ├── estimator.py
│   ├── regions.py
│   ├── sampler.py
│   ├── dise_estimator.py
│   ├── predicate_regions.py
│   ├── adaptive.py
│   ├── adaptive_estimator.py
│   ├── scheduler.py
│   ├── scheduled_estimator.py
│   ├── scheduler_experiment.py
│   ├── symbolic.py
│   ├── symbolic_regions.py
│   ├── symbolic_experiment.py
│   └── confidence.py
│
├── tests/
├── main.py
├── requirements.txt
└── README.md
```

## 4. Installation

Create and activate the Conda environment:

```bash
conda create -n dise-mini python=3.11
conda activate dise-mini
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## 5. Running the Project

Run the main experiment:

```bash
python main.py
```

Run the complete test suite:

```bash
python -m pytest -q
```

## 6. Experiments

The main program demonstrates two configurations.

### Experiment 1: Sampling

The refinement budget is set to 2.

The first two refinements classify some regions, leaving one unresolved region. The unresolved region is sampled to estimate its conditional reliability.

### Experiment 2: Symbolic refinement

The refinement budget is set to 3.

The remaining open region is split using the predicate:

$$
x \bmod 1000 = 0.
$$

All resulting regions can then be classified symbolically. No sampling is required, and the estimator returns the exact reliability for this example.

## 7. Important Limitations

This implementation intentionally simplifies several aspects of the research system.

1. It uses a finite integer input domain.
2. Symbolic region sizes are computed through exhaustive enumeration of satisfying integer values.
3. The scheduler uses a simple refinement budget rather than the complete scheduling strategy from the paper.
4. The example uses a predefined set of predicates.
5. It does not implement the complete ASIP, WSR betting confidence sequences, or the full paper's importance-sampling machinery.
6. It does not include the original system's C frontend or general-purpose program analysis.

Consequently, the implementation is intended for learning and experimentation, not as a general-purpose program reliability analyzer.

## 8. Research Reference

Ray, Arnab, and Aalok Thakkar. *How Often Does Your Program Fail?*

This project is inspired by the paper's central idea of combining symbolic reasoning and statistical estimation to assess program reliability.
