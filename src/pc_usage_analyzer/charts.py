from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from .analyzer import Summary


def save_summary_chart(summary: Summary, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    labels = [name for name, _ in summary.by_app[:5]] or ["No data"]
    values = [sec / 3600 for _, sec in summary.by_app[:5]] or [0]

    plt.figure(figsize=(7, 4))
    plt.bar(labels, values)
    plt.ylabel('Hours')
    plt.title('Top apps today')
    plt.xticks(rotation=25, ha='right')
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    return out_path
