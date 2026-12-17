"""Optional Fairlearn cross-check on the regression benchmark."""
from fairlearn.metrics import MetricFrame
from sklearn.datasets import load_diabetes
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import numpy as np
from audit import assess, partitions, SEED


def check():
    x,y=load_diabetes(scaled=False,return_X_y=True)
    train,_,test=partitions(len(y), SEED)
    codes=x[test,1].astype(int)
    x=np.delete(x,1,axis=1)
    pred=make_pipeline(StandardScaler(),Ridge()).fit(x[train],y[train]).predict(x[test])
    groups=MetricFrame(metrics=mean_absolute_error,y_true=y[test],y_pred=pred,
                       sensitive_features=codes).by_group
    ref=assess()["groups"]
    for code,mae in groups.items():
        np.testing.assert_allclose(mae,ref[f"sex code {code}"]["mae"])
    print(groups)


if __name__ == "__main__":
    check()
