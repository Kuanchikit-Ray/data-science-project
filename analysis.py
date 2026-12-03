"""Reproduce the portfolio results from the Team 01 monthly snapshot."""

import argparse
import csv
from calendar import monthrange
from pathlib import Path

import numpy as np
from scipy import stats


DATA_PATH = Path(__file__).resolve().parent / "data" / "macao_monthly_2023_2025.csv"
MONTHS = [f"{year}-{month:02}" for year in range(2023, 2026) for month in range(1, 13)]
LABELS = ("Arrivals", "Overnight", "Same-day", "Hotel guests", "Occupancy", "Bus trips")


def residualise(series, control):
    """Fit an intercept and the control, then return observed minus fitted."""
    design = np.column_stack([np.ones(len(control)), control])
    coefficients, *_ = np.linalg.lstsq(design, series, rcond=None)
    return series - design @ coefficients


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def original_monthly_data(directory):
    """Select the portfolio fields from the two original Dashboard CSV files."""
    panel = read_csv(directory / "monthly_panel_2023_01_2026_09.csv")
    demand = {
        row["date"][:7]: row for row in read_csv(directory / "demand_monthly_arrivals.csv")
    }
    rows = []
    for row in panel:
        month = row["month"]
        if month not in MONTHS:
            continue
        if float(row["visitor_arrivals"]) != float(demand[month]["arrivals"]):
            raise ValueError(f"Visitor arrivals disagree between original files for {month}.")
        rows.append({
            "month": month,
            "visitor_arrivals": row["visitor_arrivals"],
            "same_day_arrivals": demand[month]["same_day_arrivals"],
            "hotel_guests": row["hotel_guests"],
            "hotel_occupancy_pct": row["hotel_occ_pct"],
            "bus_daily_avg_10k": row["bus_daily_avg_trips_wan"],
        })
    return rows


def load_monthly_data(rows):
    if [row["month"] for row in rows] != MONTHS:
        raise ValueError("Expected one row for every month of 2023–2025, in order.")

    arrivals, same_day, guests, occupancy, bus_daily = np.array([
        [float(row[name]) for name in (
            "visitor_arrivals", "same_day_arrivals", "hotel_guests",
            "hotel_occupancy_pct", "bus_daily_avg_10k",
        )]
        for row in rows
    ]).T
    if (
        not np.isfinite([arrivals, same_day, guests, occupancy, bus_daily]).all()
        or np.any(arrivals <= 0) or np.any(bus_daily <= 0)
        or np.any(guests < 0) or np.any((same_day < 0) | (same_day > arrivals))
        or np.any((occupancy < 0) | (occupancy > 100))
    ):
        raise ValueError("Monthly data contain missing or out-of-range values.")

    days = np.array([monthrange(int(month[:4]), int(month[5:]))[1] for month in MONTHS])
    bus_trips = np.rint(bus_daily * 10_000 * days)
    return arrivals, arrivals - same_day, same_day, guests, occupancy, bus_trips


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-directory", type=Path,
        help="Optional path to the original Team 01 Dashboard/data directory.",
    )
    arguments = parser.parse_args()
    if arguments.source_directory is None:
        rows = read_csv(DATA_PATH)
    else:
        rows = original_monthly_data(arguments.source_directory)
    series = load_monthly_data(rows)
    arrivals, _, _, _, occupancy, bus_trips = series
    print(f"Macao monthly indicators, {MONTHS[0]} through {MONTHS[-1]} (n = {len(MONTHS)})")
    print("\nPearson correlations")
    print(f"{'':>15}" + "".join(f"{label:>15}" for label in LABELS))
    for label, row in zip(LABELS, np.corrcoef(series)):
        print(f"{label:>15}" + "".join(f"{value:>15.3f}" for value in row))

    adjusted = stats.pearsonr(
        residualise(occupancy, arrivals), residualise(bus_trips, arrivals)
    ).statistic
    degrees = len(MONTHS) - 3
    test_statistic = adjusted * np.sqrt(degrees / (1 - adjusted**2))
    nominal_p = 2 * stats.t.sf(abs(test_statistic), degrees)
    print(f"\nOccupancy vs bus trips, controlling for arrivals: partial r = {adjusted:.3f}")
    print(f"Nominal two-sided p = {nominal_p:.3f} (df = {degrees})")

    print("\nCalendar-month averages across 2023–2025")
    for label, offset in (("July", 6), ("October", 9)):
        print(f"{label}: {arrivals[offset::12].mean():,.0f} arrivals, "
              f"{occupancy[offset::12].mean():.1f}% occupancy")
    gap = occupancy[9::12].mean() - occupancy[6::12].mean()
    print(f"October minus July occupancy: {gap:+.1f} percentage points")

    ratio = bus_trips.reshape(-1, 3).sum(axis=1) / arrivals.reshape(-1, 3).sum(axis=1)
    print("\nQuarterly bus trips divided by visitor arrivals")
    for index, value in enumerate(ratio):
        print(f"{2023 + index // 4}Q{index % 4 + 1}: {value:.2f}")
    correlation = stats.pearsonr(np.arange(len(ratio)), ratio).statistic
    print(f"Pearson r with quarter order: {correlation:.3f}")
    print(f"First to last quarter change: {(ratio[-1] / ratio[0] - 1):+.1%}")


if __name__ == "__main__":
    main()
