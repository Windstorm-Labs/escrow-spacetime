#!/usr/bin/env python3
"""
Command-line driver for lattice_1d_modular.py (which is a library: running it
directly defines the functions and prints nothing).

Prints the 1+1D tables of CONSOLIDATED_FINDINGS.md in Windstorm-Labs/lattice-qft-test:

  1.1  two-mass protocol, N=1000, m=1, L = 4 ... 256
  1.2  single power-law exponent of dK against L over that scan
  1.3  sliding-window exponents of dK against d1 (single mass in A, m=1)
  1.4  ratio dK / (2 pi m d1) in the small-d1 window
  2.1  the d1=1 values at m=1 and m=10
  2.2  the d1 = 2..6 exponent at m=10

Usage:
    python3 run_1d_scan.py            # N=1000, the published size
    python3 run_1d_scan.py --N 400    # quicker look, smaller lattice
"""

import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lattice_1d_modular import run_single_mass_in_A, run_two_mass  # noqa: E402

L_VALUES = [4, 8, 16, 32, 64, 128, 256]
D1_VALUES = [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 20, 32, 48, 64, 96, 128, 192, 256, 384]
WINDOW = 5


def power_fit(x, y):
    """Least-squares exponent and residual scatter (natural log) of y ~ x^alpha."""
    lx, ly = np.log(x), np.log(y)
    slope, intercept = np.polyfit(lx, ly, 1)
    return slope, float(np.std(ly - (slope * lx + intercept)))


def main():
    parser = argparse.ArgumentParser(description="1+1D modular-Hamiltonian scan")
    parser.add_argument("--N", type=int, default=1000, help="chain length (default 1000)")
    N = parser.parse_args().N
    half = N // 2

    print(f"1.1 Two-mass protocol, N={N}, m=1")
    print(f"{'L':>5} {'d1':>5} {'dK':>9} {'2pi*m*L':>9} {'ratio':>10}")
    Ls, two = [L for L in L_VALUES if L // 2 < half], []
    for L in Ls:
        r = run_two_mass(N, L, 1.0)
        two.append(r["delta_K"])
        print(f"{L:>5} {r['d1']:>5} {r['delta_K']:>9.4f} {r['BW_v05']:>9.2f} {r['ratio_v05']:>10.2e}", flush=True)
    alpha, scatter = power_fit(Ls, two)
    print(f"\n1.2 Single power law dK ~ L^alpha: alpha = {alpha:.3f} (scatter {scatter:.2f})")

    d1s = [d for d in D1_VALUES if d < half]
    print(f"\nSingle mass in A, N={N}, m=1")
    print(f"{'d1':>5} {'dK':>9} {'dK/(2pi*m*d1)':>14}")
    single = {}
    for d in d1s:
        r = run_single_mass_in_A(N, d, 1.0)
        single[d] = r["delta_K"]
        print(f"{d:>5} {r['delta_K']:>9.4f} {r['ratio_d1']:>14.4f}", flush=True)

    print("\n1.3 Sliding-window exponents (5 points each)")
    pos = [d for d in d1s if d >= 2]
    for i in range(len(pos) - WINDOW + 1):
        w = pos[i:i + WINDOW]
        alpha, scatter = power_fit(w, [single[d] for d in w])
        print(f"  d1 [{w[0]:>3},{w[-1]:>3}]  alpha = {alpha:+.3f}  scatter = {scatter:.3f}")

    ratios = [single[d] / (2 * np.pi * d) for d in range(2, 7)]
    print(f"\n1.4 dK/(2 pi m d1) for d1 = 2..6: {min(ratios):.3f} to {max(ratios):.3f}")

    heavy = {d: run_single_mass_in_A(N, d, 10.0)["delta_K"] for d in range(1, 7)}
    print(f"\n2.1 d1=1: dK = {single[1]:+.3f} at m=1, {heavy[1]:+.2f} at m=10")
    alpha, _ = power_fit(range(2, 7), [heavy[d] for d in range(2, 7)])
    print(f"2.2 m=10, d1 = 2..6: alpha = {alpha:+.2f}")


if __name__ == "__main__":
    main()
