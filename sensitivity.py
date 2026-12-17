"""Repeated holdouts overlap. Describe stability, do not treat as independent."""
import csv
from pathlib import Path
from audit import assess

if __name__ == "__main__":
    with Path(__file__).with_name("sensitivity.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["seed", "clean_mae", "serum_delta", "bmi_delta", "sex_gap"])
        for seed in range(20):
            r = assess(seed)
            writer.writerow([seed, r["clean"]["mae"],
                             r["stress"]["Serum panel unavailable"]["delta_mae"],
                             r["stress"]["BMI unavailable"]["delta_mae"],
                             r["sex_gap_1_minus_2"]["difference"]])
