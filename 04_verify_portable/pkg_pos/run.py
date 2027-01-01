#!/usr/bin/env python3.10
# -*- coding: utf-8 -*-
"""Minimal reproduction entry: one-sample t-test on packaged measurements."""
import json
import os
import sys

import numpy as np
from scipy import stats

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    with open(os.path.join(ROOT, "data", "measurements.json"), encoding="utf-8") as f:
        d = json.load(f)
    x = np.asarray(d["values"], dtype=float)
    t, p = stats.ttest_1samp(x, d["null_mean"])
    out = {"n": int(x.size), "mean": float(x.mean()), "sd": float(x.std(ddof=1)),
           "t": float(t), "p": float(p)}
    print(json.dumps(out, ensure_ascii=False))
    assert out["n"] == len(d["values"])
    assert 0.0 <= out["p"] <= 1.0
    return 0


if __name__ == "__main__":
    sys.exit(main())
