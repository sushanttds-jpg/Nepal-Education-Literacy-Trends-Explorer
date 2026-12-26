"""Nepal education and literacy trends, 1981-2024, from World Bank indicators.

Reads data/nepal_education_wb.csv (made by fetch_data.py), prints the key
numbers and saves six images to outputs/.

    python education_trends_analysis.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "nepal_education_wb.csv"
OUT_DIR = ROOT / "outputs"

FIRST_YEAR = 1980  # the series before this are a single 1970 value

LIT_MALE = "SE.ADT.LITR.MA.ZS"
LIT_FEMALE = "SE.ADT.LITR.FE.ZS"
PRIMARY_GROSS = "SE.PRM.ENRR"
PRIMARY_NET = "SE.PRM.NENR"
SECONDARY_GROSS = "SE.SEC.ENRR"
GPI = "SE.ENR.PRSC.FM.ZS"

COLORS = {
    "male": "#257de0",
    "female": "#f47230",
    "primary": "#00b894",
    "secondary": "#6a4ce2",
    "ink": "#1f2328",
    "muted": "#5b6470",
    "context": "#b4bcc6",
    "grid": "#e6e9ed",
}

ORDINALS = {2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth"}


SOURCE_NOTE = "Source: World Bank, World Development Indicators (UNESCO Institute for Statistics data)"



def lowest(rank):
    return "the lowest" if rank == 1 else f"the {ORDINALS[rank]}-lowest"


# ── Data ──────────────────────────────────────────────────────────────────────

def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    return df[df["year"] >= FIRST_YEAR].copy()


def series(df, indicator, country="NPL"):
    """One indicator for one country as a Series indexed by year (only years with data)."""
    rows = df[(df["indicator"] == indicator) & (df["country_code"] == country)]
    return rows.set_index("year")["value"].sort_index()


def literacy_gap(df, country="NPL"):
    """Male minus female adult literacy, in percentage points, for each year both were measured."""
    gap = series(df, LIT_MALE, country) - series(df, LIT_FEMALE, country)
    return gap.dropna()


def points_per_year(values, since):
    """Average yearly change from `since` to the last value.

    Divides by the real number of years, so it works when surveys are unevenly spaced.
    """
    values = values.loc[since:]
    years = values.index[-1] - values.index[0]
    if years == 0:
        raise ValueError(f"Need at least two years of data from {since}")
    return (values.iloc[-1] - values.iloc[0]) / years


def change_by_decade(values):
    """Average value in each decade, and the change from the previous decade.

    `values` is a Series indexed by year. Decades with no data are left out, so with
    sparse series like literacy the change can span more than ten years of real time.
    """
    decades = (values.index // 10 * 10).rename("decade")
    out = values.groupby(decades).mean().to_frame("average")
    out["change"] = out["average"].diff()
    return out


def latest_by_country(df, indicator):
    """Most recent value per country, with the year it is from."""
    rows = df[df["indicator"] == indicator].sort_values("year")
    return rows.groupby("country").tail(1).set_index("country")[["year", "value"]]


def south_asia_literacy(df):
    male = latest_by_country(df, LIT_MALE).rename(columns={"value": "male", "year": "year_male"})
    female = latest_by_country(df, LIT_FEMALE).rename(columns={"value": "female", "year": "year"})
    table = female.join(male)
    table["gap"] = table["male"] - table["female"]
    return table.sort_values("female")


def over_100_since(values):
    """First year from which every later value is above 100 (None if the last one is not)."""
    below = values[values <= 100]
    later = values if below.empty else values[values.index > below.index.max()]
    return int(later.index.min()) if len(later) else None


def summarise(df):
    """The headline numbers, all computed from the data."""
    male, female = series(df, LIT_MALE), series(df, LIT_FEMALE)
    gap = male - female
    gpi = series(df, GPI)
    secondary = series(df, SECONDARY_GROSS)
    primary = series(df, PRIMARY_GROSS)
    net_2010s = series(df, PRIMARY_NET).loc[2010:2019]
    first_parity_year = int(gpi[gpi >= 1].index.min())
    sa = south_asia_literacy(df)
    nepal_rank_from_bottom = list(sa.index).index("Nepal") + 1

    return {
        "lit_first_year": int(female.index.min()),
        "lit_last_year": int(female.index.max()),
        "female_first": female.iloc[0],
        "female_last": female.iloc[-1],
        "male_first": male.iloc[0],
        "male_last": male.iloc[-1],
        "gap_first": gap.iloc[0],
        "gap_last": gap.iloc[-1],
        "gap_max": gap.max(),
        "gap_max_year": int(gap.idxmax()),
        "female_pace": points_per_year(female, int(gap.idxmax())),
        "male_pace": points_per_year(male, int(gap.idxmax())),
        "gpi_first": gpi.iloc[0],
        "gpi_first_year": int(gpi.index.min()),
        "gpi_parity_year": first_parity_year,
        "gpi_peak": gpi.max(),
        "gpi_peak_year": int(gpi.idxmax()),
        "gpi_drop_from_peak": gpi.max() - gpi.iloc[-1],
        "gpi_last": gpi.iloc[-1],
        "gpi_last_year": int(gpi.index.max()),
        "secondary_first": secondary.iloc[0],
        "secondary_first_year": int(secondary.index.min()),
        "secondary_last": secondary.iloc[-1],
        "secondary_last_year": int(secondary.index.max()),
        "primary_over_100_since": over_100_since(primary),
        "primary_peak": primary.max(),
        "primary_peak_year": int(primary.idxmax()),
        "net_2010s_min": net_2010s.min(),
        "net_2010s_max": net_2010s.max(),
        "sa_countries": len(sa),
        "nepal_female_rank_from_bottom": nepal_rank_from_bottom,
    }


def save_tables(df, out_dir):
    """Write the numbers behind the charts as CSV files."""
    out_dir.mkdir(exist_ok=True)
    tables = {
        "literacy_gap.csv": literacy_gap(df).rename("gap_points").rename_axis("year"),
        "south_asia_literacy.csv": south_asia_literacy(df),
        "female_literacy_by_decade.csv": change_by_decade(series(df, LIT_FEMALE)),
        "gender_parity_by_decade.csv": change_by_decade(series(df, GPI)),
    }
    for name, table in tables.items():
        table.round(2).to_csv(out_dir / name)
    return sorted(tables)


# ── Chart helpers ─────────────────────────────────────────────────────────────

def style_axes(ax):
    ax.set_facecolor("white")
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    for side in ["left", "bottom"]:
        ax.spines[side].set_color(COLORS["context"])
    ax.tick_params(colors=COLORS["muted"], labelsize=9)
    ax.grid(color=COLORS["grid"], linewidth=0.8)
    ax.set_axisbelow(True)


LABEL_X = 2026.5  # every end label starts at the same x, so they line up


def end_label(ax, s, text, color, label_y=None):
    """Mark the last point and put its label at LABEL_X, joined by a thin line."""
    y = s.iloc[-1] if label_y is None else label_y
    ax.annotate(text, xy=(s.index[-1], s.iloc[-1]), xytext=(LABEL_X, y), textcoords="data",
                va="center", ha="left", fontsize=9, color=COLORS["ink"], fontweight="bold",
                annotation_clip=False,
                arrowprops={"arrowstyle": "-", "color": COLORS["context"], "lw": 0.8,
                            "shrinkA": 2, "shrinkB": 4})
    ax.plot(s.index[-1], s.iloc[-1], "o", color=color, markersize=6,
            markeredgecolor="white", markeredgewidth=1.5, zorder=4)


# ── Panels (each draws on a given axes, so the dashboard reuses them) ─────────

def draw_literacy(ax, df):
    male, female = series(df, LIT_MALE), series(df, LIT_FEMALE)
    ax.fill_between(male.index, female.values, male.values, color=COLORS["context"], alpha=0.25, lw=0)
    for s, key in [(male, "male"), (female, "female")]:
        ax.plot(s.index, s.values, color=COLORS[key], lw=2, marker="o", markersize=4.5,
                markeredgecolor="white", markeredgewidth=1)
    end_label(ax, male, f"Men {male.iloc[-1]:.0f}%", COLORS["male"])
    end_label(ax, female, f"Women {female.iloc[-1]:.0f}%", COLORS["female"])
    gap = male - female
    year = int(gap.idxmax())
    ax.annotate(f"gap {gap.max():.0f} pts\nin {year}", xy=(year, (male[year] + female[year]) / 2),
                ha="center", va="center", fontsize=8.5, color=COLORS["muted"])
    ax.set_ylim(0, 100)
    ax.set_xlim(FIRST_YEAR, 2026)
    ax.set_ylabel("Adults (15+) who can read and write, %", color=COLORS["muted"], fontsize=9)


def draw_enrollment(ax, df):
    lines = [
        (series(df, PRIMARY_GROSS), COLORS["primary"], "-", "Primary (gross)"),
        (series(df, PRIMARY_NET), COLORS["primary"], "--", "Primary (net)"),
        (series(df, SECONDARY_GROSS), COLORS["secondary"], "-", "Secondary (gross)"),
    ]
    ax.axhline(100, color=COLORS["context"], lw=1, ls=":")
    label_ys = {"Primary (gross)": None, "Primary (net)": 104, "Secondary (gross)": 82}
    for s, color, ls, label in lines:
        marker = "o" if ls == "--" else None  # net enrolment has gaps, so show the observed years
        ax.plot(s.index, s.values, color=color, lw=2, ls=ls, marker=marker, markersize=3.5)
        end_label(ax, s, f"{label} {s.iloc[-1]:.0f}%", color, label_y=label_ys[label])
    ax.set_ylim(0, 160)
    ax.set_xlim(FIRST_YEAR, 2026)
    ax.set_ylabel("Enrolment, % of official school-age population", color=COLORS["muted"], fontsize=9)


def draw_gpi(ax, df):
    gpi = series(df, GPI)
    ax.axhline(1, color=COLORS["context"], lw=1.2, ls="--")
    ax.text(FIRST_YEAR + 1, 1.015, "parity (1.0)", color=COLORS["muted"], fontsize=8.5, va="bottom")
    ax.plot(gpi.index, gpi.values, color=COLORS["female"], lw=2)
    peak_year = int(gpi.idxmax())
    ax.annotate(f"peak {gpi.max():.2f} ({peak_year})", xy=(peak_year, gpi.max()), xytext=(0, 10),
                textcoords="offset points", ha="center", fontsize=8.5, color=COLORS["ink"])
    end_label(ax, gpi, f"{gpi.iloc[-1]:.2f}", COLORS["female"])
    ax.set_ylim(0.2, 1.2)
    ax.set_xlim(FIRST_YEAR, 2026)
    ax.set_ylabel("Girls enrolled per boy (GPI)", color=COLORS["muted"], fontsize=9)


def draw_gap(ax, df):
    gap = literacy_gap(df)
    ax.plot(gap.index, gap.values, color=COLORS["ink"], lw=2, marker="o", markersize=4.5,
            markeredgecolor="white", markeredgewidth=1)
    peak_year = int(gap.idxmax())
    ax.annotate(f"widest: {gap.max():.0f} pts ({peak_year})", xy=(peak_year, gap.max()), xytext=(0, 10),
                textcoords="offset points", ha="center", fontsize=8.5, color=COLORS["ink"])
    end_label(ax, gap, f"{gap.iloc[-1]:.0f} pts", COLORS["ink"])
    ax.set_ylim(0, 40)
    ax.set_xlim(FIRST_YEAR, 2026)
    ax.set_ylabel("Men's literacy minus women's, points", color=COLORS["muted"], fontsize=9)


def draw_south_asia(ax, df):
    table = south_asia_literacy(df)
    y = range(len(table))
    ax.hlines(y, table["female"], table["male"], color=COLORS["context"], lw=2.5, zorder=1)
    ax.scatter(table["female"], y, color=COLORS["female"], s=55, zorder=3, label="Women",
               edgecolor="white", linewidth=1.2)
    ax.scatter(table["male"], y, color=COLORS["male"], s=55, zorder=3, label="Men",
               edgecolor="white", linewidth=1.2)
    ax.set_yticks(list(y))
    ax.set_yticklabels([f"{c} ({int(r.year)})" for c, r in table.iterrows()], fontsize=9)
    for label in ax.get_yticklabels():
        if label.get_text().startswith("Nepal"):
            label.set_fontweight("bold")
            label.set_color(COLORS["ink"])
    for i, (_, r) in enumerate(table.iterrows()):
        ax.text(r["female"] - 1.5, i, f"{r['female']:.0f}", ha="right", va="center", fontsize=8.5,
                color=COLORS["ink"])
        ax.text(r["male"] + 1.5, i, f"{r['male']:.0f}", ha="left", va="center", fontsize=8.5,
                color=COLORS["ink"])
    ax.set_xlim(30, 100)
    ax.set_xlabel("Adult literacy, %", color=COLORS["muted"], fontsize=9)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.grid(axis="y", visible=False)


# ── Figures ───────────────────────────────────────────────────────────────────

def titles(s):
    return {
        "literacy": (
            (f"Women's literacy rose from {s['female_first']:.0f}% to {s['female_last']:.0f}%, "
            f"but they still trail men by {s['gap_last']:.0f} points"),
            (f"Adult literacy (15+), Nepal, {s['lit_first_year']}-{s['lit_last_year']}. "
            "Dots are census and survey years; lines join them."),
        ),
        "enrollment": (
            f"Secondary enrolment went from {s['secondary_first']:.0f}% to {s['secondary_last']:.0f}%",
            ("Gross enrolment counts every pupil, including over-age and repeating ones, so it can pass 100%. "
            "Net counts only children of official age."),
        ),
        "parity": (
            (f"Girls caught up with boys in school by {s['gpi_parity_year']}, "
            f"but the index has slipped back to {s['gpi_last']:.2f}"),
            ("Gender parity index of gross enrolment, primary and secondary combined. "
            "Above 1 means more girls than boys enrolled, relative to population."),
        ),
        "gap": (
            (f"The literacy gap between men and women peaked at {s['gap_max']:.0f} points in "
             f"{s['gap_max_year']} and is still {s['gap_last']:.0f}"),
            (f"Adult literacy (15+), men minus women, {s['lit_first_year']}-{s['lit_last_year']}. "
             "Women's literacy has risen faster than men's since the gap peaked."),
        ),
        "south_asia": (
            (f"Nepal has {lowest(s['nepal_female_rank_from_bottom'])} women's literacy "
             f"of the {s['sa_countries']} South Asian countries shown"),
            "Latest adult literacy (15+) for each country; the year differs by country.",
        ),
    }


def save_single(draw, key, filename, df, summary, out_dir, size=(10, 5.5)):
    fig, ax = plt.subplots(figsize=size, facecolor="white")
    style_axes(ax)
    draw(ax, df)
    title, subtitle = titles(summary)[key]
    fig.text(0.01, 0.99, title, fontsize=13.5, fontweight="bold", color=COLORS["ink"], va="top")
    fig.text(0.01, 0.925, subtitle, fontsize=9.5, color=COLORS["muted"], va="top", wrap=True)
    fig.text(0.01, 0.01, SOURCE_NOTE, fontsize=8, color=COLORS["muted"])
    if key == "south_asia":
        fig.subplots_adjust(left=0.2, right=0.97, top=0.82, bottom=0.16)
    else:
        fig.subplots_adjust(left=0.09, right=0.8, top=0.82, bottom=0.12)
    path = out_dir / filename
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def save_dashboard(df, summary, out_dir):
    fig, axes = plt.subplots(2, 2, figsize=(16, 10.5), facecolor="white")
    panels = [
        (draw_literacy, "Adult literacy by sex"),
        (draw_enrollment, "School enrolment"),
        (draw_gpi, "Gender parity in enrolment"),
        (draw_south_asia, "Adult literacy across South Asia (latest year)"),
    ]
    for ax, (draw, name) in zip(axes.flat, panels):
        style_axes(ax)
        draw(ax, df)
        ax.set_title(name, loc="left", fontsize=11.5, fontweight="bold", color=COLORS["ink"], pad=10)
    fig.suptitle(
        f"Nepal education, {summary['lit_first_year']}-{summary['secondary_last_year']}: "
        f"women's literacy up from {summary['female_first']:.0f}% to {summary['female_last']:.0f}%, "
        f"secondary enrolment from {summary['secondary_first']:.0f}% to {summary['secondary_last']:.0f}%",
        x=0.01, ha="left", fontsize=15, fontweight="bold", color=COLORS["ink"],
    )
    fig.text(0.01, 0.01, SOURCE_NOTE, fontsize=8.5, color=COLORS["muted"])
    fig.subplots_adjust(left=0.07, right=0.9, top=0.9, bottom=0.07, hspace=0.32, wspace=0.42)
    path = out_dir / "dashboard.png"
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path


def main():
    df = load_data()
    s = summarise(df)
    OUT_DIR.mkdir(exist_ok=True)

    saved = [
        save_single(draw_literacy, "literacy", "literacy_trends.png", df, s, OUT_DIR),
        save_single(draw_enrollment, "enrollment", "enrollment_trends.png", df, s, OUT_DIR),
        save_single(draw_gpi, "parity", "gender_parity.png", df, s, OUT_DIR),
        save_single(draw_gap, "gap", "literacy_gap.png", df, s, OUT_DIR),
        save_single(draw_south_asia, "south_asia", "south_asia_comparison.png", df, s, OUT_DIR, size=(9, 5)),
        save_dashboard(df, s, OUT_DIR),
    ]

    for name in save_tables(df, OUT_DIR / "tables"):
        print(f"saved outputs/tables/{name}")

    print("\nNepal education trends (World Bank WDI)\n")
    print(f"Women's literacy:  {s['female_first']:.1f}% ({s['lit_first_year']}) -> "
          f"{s['female_last']:.1f}% ({s['lit_last_year']})")
    print(f"Men's literacy:    {s['male_first']:.1f}% -> {s['male_last']:.1f}%")
    print(f"Literacy gap:      {s['gap_first']:.1f} -> {s['gap_last']:.1f} points "
          f"(widest {s['gap_max']:.1f} in {s['gap_max_year']})")
    print(f"Speed since {s['gap_max_year']}:  women +{s['female_pace']:.2f}, "
          f"men +{s['male_pace']:.2f} points a year")
    print(f"Gender parity:     {s['gpi_first']:.2f} ({s['gpi_first_year']}), first >= 1 in "
          f"{s['gpi_parity_year']}, peak {s['gpi_peak']:.2f} ({s['gpi_peak_year']}), "
          f"{s['gpi_last']:.2f} ({s['gpi_last_year']})")
    print(f"                   fell {s['gpi_drop_from_peak']:.2f} from the peak "
          f"({s['gpi_last_year'] - s['gpi_peak_year']} years)")
    print(f"Secondary (gross): {s['secondary_first']:.1f}% ({s['secondary_first_year']}) -> "
          f"{s['secondary_last']:.1f}% ({s['secondary_last_year']})")
    print(f"Primary (gross):   above 100% since {s['primary_over_100_since']}, "
          f"peak {s['primary_peak']:.0f}% ({s['primary_peak_year']})")
    print(f"Primary (net):     {s['net_2010s_min']:.0f}-{s['net_2010s_max']:.0f}% in the 2010s")
    print()
    print(south_asia_literacy(df)[["year", "female", "male", "gap"]].round(1).to_string())
    print()
    for path in saved:
        print(f"saved {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
