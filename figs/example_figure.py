from pathlib import Path

import matplotlib.pyplot as plt


def example_figure(out: Path, width: float, aspect: float = 0.6) -> None:
    """Generates a Test Figure

    Args:
        out (Path): The directory to which the figure is saved.
        width (float): Figure width in inches, i.e. its printed width in the report.
        aspect (float): Height as a fraction of the width.
    """
    name = Path(__file__).stem
    output_file = out / f"{name}.pdf"
    print(name)
    fig, ax = plt.subplots(figsize=(width, width * aspect), layout="constrained")
    ax.plot([1, 2, 3], [4, 1, 5])
    fig.savefig(output_file)
    plt.close(fig)
