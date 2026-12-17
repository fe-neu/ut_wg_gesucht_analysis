from pathlib import Path

from example_figure import example_figure

FIGURES = [
    example_figure,
]

FIGURE_BUILD_PATH = Path(__file__).resolve().parents[1] / "report" / "figures"
FIGURE_WIDTH  = 5.5 #NeurIPS Textwidth is 5.5 Inches 

def main():
    """Generate all Figures"""

    print(f"Creating Output-Folder in: {FIGURE_BUILD_PATH}")
    FIGURE_BUILD_PATH.mkdir(parents=True, exist_ok=True)

    print(f"Generating {len(FIGURES)} Figures")

    for figure in FIGURES:
        figure(out=FIGURE_BUILD_PATH, width=FIGURE_WIDTH)

    print("Done!")


if __name__ == "__main__":
    main()