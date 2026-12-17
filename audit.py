"""Offline model assessment. No clinical use."""
import json
from review import review_required
from pathlib import Path
from math import ceil
import numpy as np
from sklearn.datasets import load_diabetes
from sklearn.dummy import DummyRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42


def partitions(n, seed):
    dev, test = train_test_split(np.arange(n), test_size=.25, random_state=seed)
    train, cal = train_test_split(dev, test_size=.25, random_state=seed + 1)
    return train, cal, test


def radius(errors, level=.90):
    """Finite-sample split conformal order statistic."""
    rank = ceil((len(errors) + 1) * level)
    if rank > len(errors):
        return float("inf")
    return float(np.sort(errors)[rank - 1])


def interval(values, seed=SEED):
    """Percentile bootstrap of the mean, conditional on the fitted model."""
    values = np.asarray(values)
    draws = np.random.default_rng(seed).choice(values, (5000, len(values)))
    return np.quantile(draws.mean(axis=1), [.025, .975]).tolist()


def group_gap(a, b):
    rng = np.random.default_rng(SEED)
    def sample(x):
        return rng.choice(x, (5000, len(x))).mean(axis=1)
    return dict(difference=float(a.mean()-b.mean()),
                ci95=np.quantile(sample(a)-sample(b), [.025, .975]).tolist())


def summary(errors, width):
    return dict(n=len(errors), mae=float(errors.mean()), ci95=interval(errors),
                covered=int(sum(errors <= width)), coverage=float(np.mean(errors <= width)))


def assess(seed=SEED):
    data = load_diabetes(scaled=False)
    X, y = data.data, data.target
    train, cal, test = partitions(len(y), seed)
    sex = X[test, data.feature_names.index("sex")]
    features = [name for name in data.feature_names if name != "sex"]
    X = X[:, [data.feature_names.index(name) for name in features]]
    model = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=1.0))
    model.fit(X[train], y[train])
    base = DummyRegressor(strategy="median").fit(X[train], y[train])
    width = radius(abs(y[cal] - model.predict(X[cal])))
    def errors(x):
        return abs(y[test] - model.predict(x))
    clean = errors(X[test])
    ref = abs(y[test] - base.predict(X[test]))
    groups = {f"sex code {int(g)}": sex == g for g in np.unique(sex)}
    age = X[test, features.index("age")]
    groups.update({"age under 50": age < 50, "age 50+": age >= 50})
    results = dict(seed=seed, sizes=list(map(len, [train, cal, test])),
                   baseline_mae=float(ref.mean()), clean=summary(clean, width),
                   improvement_ci95=interval(ref-clean), half_width=width,
                   groups={g: summary(clean[m], width) for g, m in groups.items()},
                   sex_gap_1_minus_2=group_gap(clean[sex == 1], clean[sex == 2]),
                   stress={})
    for name, cols in {"BMI unavailable": ["bmi"], "Serum panel unavailable": features[-6:],
                       "Blood pressure unavailable": ["bp"]}.items():
        x = X[test].copy()
        x[:, [features.index(c) for c in cols]] = np.nan
        err = errors(x)
        results["stress"][name] = dict(**summary(err, width),
                                      delta_mae=float((err-clean).mean()),
                                      delta_ci95=interval(err-clean))
    # Interventional linear SHAP on the training background, in outcome units.
    z = model[:-1].transform(X[test])
    center = model[:-1].transform(X[train]).mean(axis=0)
    coef = model[-1].coef_
    phi = (z - center) * coef
    expected = float(model[-1].intercept_ + center @ coef)
    results["explanation"] = dict(
        expected=expected, mean_abs=dict(zip(features, np.abs(phi).mean(axis=0).tolist())),
        reconstruction_error=float(abs(expected + phi.sum(axis=1) - model.predict(X[test])).max()))
    results["intersections"] = {}
    for code in [1, 2]:
        for band in ["age under 50", "age 50+"]:
            mask = (sex == code) & groups[band]
            results["intersections"][f"code {code}, {band}"] = summary(clean[mask], width)

    # Nested missingness sets allow paired comparisons across increasing outages.
    results["review"] = []
    for pattern in ["Random", "Age 50+ first"]:
        order = np.random.default_rng(seed).permutation(len(test))
        if pattern != "Random":
            order = order[np.argsort(age[order] < 50, kind="stable")]
        for pct in [10, 25, 50]:
            x = X[test].copy()
            x[order[:round(len(test)*pct/100)], -6:] = np.nan
            flags = review_required(x, features)
            imputed = errors(x)
            kept = abs(y[test][~flags] - model.predict(x[~flags]))
            results["review"].append(dict(
                pattern=pattern, pct=pct, reviewed=int(flags.sum()), scored=int((~flags).sum()),
                mae_all=float(imputed.mean()), mae_retained=float(kept.mean()),
                same_rows_delta=float((kept - imputed[~flags]).mean()),
                affected_delta=float((imputed[flags] - clean[flags]).mean()),
                rates={k:float(flags[m].mean()) for k,m in groups.items()}))
    return results


if __name__ == "__main__":
    output = Path(__file__).with_name("results.json")
    output.write_text(json.dumps(assess(), indent=2, allow_nan=False) + "\n")
    print(output.read_text())
