"""Writers for aggregate results (JSON/CSV tables and static PNG figures) under results/."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


def _clean(obj):
    if isinstance(obj, dict):
        return {str(k): _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, (np.floating, float)):
        return None if np.isnan(obj) else float(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    return obj


def save_json(name: str, payload: dict) -> Path:
    """Write ``results/<name>.json`` with aggregate metrics."""
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / f"{name}.json"
    path.write_text(json.dumps(_clean(payload), indent=2))
    return path


def save_table(name: str, table: pd.DataFrame) -> Path:
    """Write ``results/<name>.csv`` (rows are models/settings, never dates)."""
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / f"{name}.csv"
    table.to_csv(path, float_format="%.6g")
    return path


def save_bar(name: str, labels: list, values: list, title: str, xlabel: str, ylabel: str,
             reference: list | None = None) -> Path:
    """Static bar chart; optional paper reference values drawn as markers."""
    RESULTS_DIR.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = np.arange(len(labels))
    ax.bar(x, values, label="replication")
    if reference is not None:
        ax.plot(x, reference, "ro", label="paper")
    ax.set_xticks(x, [str(v) for v in labels], rotation=45)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend()
    fig.tight_layout()
    path = RESULTS_DIR / f"{name}.png"
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def verdict(value: float, reference: float) -> str:
    """'reproduced' within 10% of the paper's value with the same sign, 'not reproduced' when the
    sign differs or the difference exceeds 50%, otherwise 'partially reproduced'."""
    if value is None or reference is None or np.isnan(value):
        return "not reproduced"
    if reference == 0:
        return "reproduced" if abs(value) < 0.005 else "not reproduced"
    if np.sign(value) != np.sign(reference):
        return "not reproduced"
    rel = abs(value - reference) / abs(reference)
    return "reproduced" if rel <= 0.10 else ("not reproduced" if rel > 0.50 else "partially reproduced")


def compare_table(values: dict, reference: dict) -> pd.DataFrame:
    """Rows: metrics present in both dicts; columns: replication, paper, verdict."""
    rows = {k: {"replication": values[k], "paper": reference[k], "verdict": verdict(values[k], reference[k])}
            for k in reference if k in values}
    return pd.DataFrame(rows).T
