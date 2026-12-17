"""Fixed holdout benchmark. Positive class is malignant."""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (confusion_matrix, roc_auc_score, average_precision_score,
                             brier_score_loss)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

SEED = 42


def metrics(y, prob, threshold):
    tn, fp, fn, tp = map(int, confusion_matrix(y, prob >= threshold, labels=[0, 1]).ravel())
    return dict(threshold=threshold, tn=tn, fp=fp, fn=fn, tp=tp,
                accuracy=(tp+tn)/len(y), sensitivity=tp/(tp+fn), specificity=tn/(tn+fp),
                fnr=fn/(fn+tp), precision=tp/max(1,tp+fp), f1=2*tp/(2*tp+fp+fn))


def calibration(y, prob):
    bins = np.minimum((prob*5).astype(int), 4)
    return [dict(bin=i, n=int(sum(bins == i)), predicted=float(prob[bins == i].mean()),
                 observed=float(y[bins == i].mean())) for i in np.unique(bins).tolist()]


def split():
    x, labels = load_breast_cancer(return_X_y=True)
    y = (labels == 0).astype(int)
    a, b, c, d = train_test_split(x, y, test_size=.25, random_state=SEED, stratify=y)
    scaler = StandardScaler().fit(a)
    return scaler.transform(a), scaler.transform(b), c, d


def evaluate(y, p):
    return dict(roc_auc=float(roc_auc_score(y,p)), average_precision=float(average_precision_score(y,p)),
                brier=float(brier_score_loss(y,p)), calibration=calibration(y,p),
                thresholds=[metrics(y,p,t/100) for t in range(5,100,5)])


@threadpool_limits.wrap(limits=1)
def benchmark(extra=False):
    a,b,c,d = split()
    models = {
        "Logistic regression": LogisticRegression(max_iter=2000),
        "Random forest": RandomForestClassifier(n_estimators=200,random_state=SEED),
        "Gradient boosting": HistGradientBoostingClassifier(random_state=SEED),
        "Neural network": MLPClassifier(hidden_layer_sizes=(32, 12), solver="lbfgs",
                                        max_iter=1500, random_state=SEED)}
    if extra:
        from xgboost import XGBClassifier
        from optional_models import torch_scores
        models["XGBoost"] = XGBClassifier(n_jobs=1,random_state=SEED)
    reports = {}
    noisy = b + np.random.default_rng(SEED).normal(0, .25, b.shape)
    for name, model in models.items():
        model.fit(a,c)
        reports[name] = evaluate(d,model.predict_proba(b)[:,1])
        reports[name]["noise"] = metrics(d,model.predict_proba(noisy)[:,1],.5)
    if extra:
        p,q = torch_scores(a,c,b,noisy)
        reports["PyTorch"] = evaluate(d,p)
        reports["PyTorch"]["noise"] = metrics(d,q,.5)
    return reports
