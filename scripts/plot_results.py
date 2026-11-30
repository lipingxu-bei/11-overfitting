"""Generate figures and summary tables from completed experiments."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results" / "baseline"
FIG = ROOT / "figures"


def read(name, folder=BASE):
    return pd.read_csv(folder / f"{name}.csv")


def plot(name, series, xlabel, title, ticks=None):
    fig, ax = plt.subplots(figsize=(7.2, 4.4), layout="constrained")
    for x, y, label in series:
        ax.plot(x, y, marker="o", label=label)
    if ticks is not None:
        ax.set_xticks(range(len(ticks)), ticks)
    ax.set(xlabel=xlabel, ylabel="ROC AUC", title=title)
    ax.grid(alpha=.25)
    if name == "q1-tree-depth":
        for left, right, label, color in [(-.5, .5, "Underfit", "#e8eefa"),
                                          (.5, 2.5, "Suitable", "#e6f4eb"),
                                          (2.5, 5.5, "Overfit", "#faece6")]:
            ax.axvspan(left, right, color=color, zorder=0)
            ax.text((left + right) / 2, .05, label, ha="center", transform=ax.get_xaxis_transform())
    ax.legend()
    fig.savefig(FIG / f"{name}.png", dpi=170)
    plt.close(fig)


def main():
    FIG.mkdir(exist_ok=True)
    depth = read("E1-complexity")
    samples = read("E1-sample-features").groupby(["n", "noise_features"])[
        ["train_auc", "validation_auc"]
    ].mean().reset_index()
    selection = read("E6-repeated-selection").groupby("candidates")[
        ["reused_holdout_auc", "fresh_audit_auc"]
    ].mean()
    positions = range(len(depth))
    plot("q1-tree-depth", [(positions, depth.train_auc, "Training"),
                           (positions, depth.validation_auc, "Validation")],
         "Maximum tree depth", "Decision tree complexity", depth.depth)
    plot("q2-learning-curves", [(rows.n, rows.validation_auc, f"+{noise} noise features")
                                for noise, rows in samples.groupby("noise_features")],
         "Training sample size", "Validation learning curves")
    plot("q6-holdout-reuse", [(range(len(selection)), selection.reused_holdout_auc, "Reused holdout"),
                             (range(len(selection)), selection.fresh_audit_auc, "Fresh data")],
         "Number of candidates", "Selecting the best holdout score", selection.index)
    tables = ROOT / "results" / "tables"
    tables.mkdir(exist_ok=True)
    e4 = pd.concat([read("E4-feature-selection").assign(k=20),
                    read("E4-feature-selection", ROOT / "results" / "e4-k5").assign(k=5)])
    validation = samples.pivot(index="n", columns="noise_features", values="validation_auc")
    validation["difference"] = validation[0] - validation[300]
    items = {
        "q1-depth": depth.set_index("depth"),
        "q2-means": samples.set_index(["n", "noise_features"]),
        "q2-validation-differences": validation,
        "q3-cv": read("E2-cv").groupby("model").auc.agg(["mean", "std", "min", "max"]),
        "q3-top-deletions": read("E2-case-deletion").sort_values(
            ["mean_absolute_probability_change", "removed_train_index"],
            ascending=[False, True]).head(3).set_index("removed_train_index"),
        "q4-scaling": read("E3-scaling").set_index("scaler_fit"),
        "q4-feature-selection": e4.groupby(["k", "method"]).auc.mean(),
        "q5-patient-split": read("E5-patient-split").groupby("method")[["auc", "overlap_patients"]].mean(),
        "q6-candidates": selection,
        "q7-domain-shift": read("E7-domain-shift").pivot(index="model", columns="cohort", values="auc"),
    }
    for name, table in items.items():
        table.to_csv(tables / f"{name}.csv", float_format="%.8f")


if __name__ == "__main__":
    main()
