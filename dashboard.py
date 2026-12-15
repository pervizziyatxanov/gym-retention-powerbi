"""A static Python benchmark. Open the PBIP to work with the actual report."""
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

from expected_values import ROOT, benchmarks

INK = "#142f3d"
TEAL = "#007366"
GREY = "#536873"


def main():
    months, clubs = benchmarks()
    june = months.iloc[-1]
    fig = plt.figure(figsize=(13, 6.1), facecolor="#F2F6F5")
    fig.text(.06, .90, "Who has stopped visiting?", color=INK, weight="bold", fontsize=23)
    fig.text(.06, .84, "June 2026   /   Synthetic attendance data   /   Independent Python calculation",
             color=GREY, fontsize=11)
    fig.text(.06, .73, f"{june.at_risk:.0f} of {june.eligible:.0f} eligible members had no recorded visit in the last 21 days.",
             color=TEAL, fontsize=17, weight="bold")
    ax = fig.add_axes([.10, .24, .35, .34], facecolor="#F2F6F5")
    ax.set_title("Absence rate by month", loc="left", fontsize=14, weight="bold", color=INK, pad=15)
    ax.plot(["Jan", "Feb", "Mar", "Apr", "May", "Jun"], months.risk_share,
            color=TEAL, linewidth=2.5, marker="o", markersize=8)
    ax.set_ylim(0, .105)
    ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.grid(axis="y", color="#D7E1DF")
    ax.set_axisbelow(True)
    for i, v in enumerate(months.risk_share):
        ax.annotate(f"{v:.1%}", (i, v), xytext=(0, 10), textcoords="offset points", ha="center", color=INK)
    club_ax = fig.add_axes([.60, .24, .34, .34], facecolor="#F2F6F5")
    club_ax.set_title("June by club", loc="left", color=INK, fontsize=14, weight="bold", pad=15)
    ordered = clubs.sort_values("risk_share")
    bars = club_ax.barh(ordered.index, ordered.risk_share, height=.5, color=TEAL)
    club_ax.bar_label(bars, labels=[f"{r.risk_share:.1%}  ({r.at_risk}/{r.eligible})"
                                  for _, r in ordered.iterrows()], padding=6, color=INK)
    club_ax.set_xlim(0, .132)
    club_ax.set_xticks([])
    for panel in (ax, club_ax):
        panel.spines[:].set_visible(False)
        panel.tick_params(length=0, labelsize=11, colors=GREY)
    fig.text(.06, .10, "Eligibility requires the same subscription to cover June 9 through June 30. Visits count from June 10 onward.",
             fontsize=11, color=GREY)
    fig.savefig(ROOT / "docs" / "overview.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
