"""Illustrative data quality control. Does not establish clinical safety."""
import numpy as np


def review_required(records, columns):
    x = np.asarray(records, dtype=float)
    if x.ndim != 2 or x.shape[1] != len(columns) or len(set(columns)) != len(columns):
        raise ValueError("Expected one unique name per input column")
    required = ["bmi", "s1", "s2", "s3", "s4", "s5", "s6"]
    indices = [list(columns).index(c) for c in required]
    return ~np.isfinite(x[:, indices]).all(axis=1)
