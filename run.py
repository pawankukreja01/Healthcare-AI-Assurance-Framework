"""Regenerate evidence and the offline dashboard from local benchmarks."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
os.environ.setdefault("LOKY_MAX_CPU_COUNT","1")
from audit import assess
from classification import benchmark
from report import render

ROOT = Path(__file__).resolve().parent

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extra",action="store_true",help="Add PyTorch and XGBoost")
    args = parser.parse_args()
    r = assess()
    c = benchmark(args.extra)
    subprocess.run([sys.executable, str(ROOT/"sensitivity.py")], check=True)
    evidence = json.dumps(dict(diabetes=r, classification=c), allow_nan=False, indent=2)
    (ROOT/"evidence.json").write_text(evidence,encoding="utf8")
    html = (ROOT/"template.html").read_text(encoding="utf8").replace("/*DATA*/", evidence)
    (ROOT/"Dashboard.html").write_text(html,encoding="utf8")
    render(ROOT, r, c)
    print("Saved Dashboard.html, Review.pdf, sensitivity.csv and evidence.json")
