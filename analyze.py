# analyze.py
# SUMMARY
# 1. What matters: km_since_service (corr +0.40; breakdown rate 3% -> 57% from lowest to top quartile)
#    and avg_daily_km (+0.25). Cars run hard and long past their last service break down most.
# 2. What does NOT matter: total mileage (odometer_km) and age_years both have corr 0.00, even
#    though they look like the obvious answer. load_factor (+0.22) is dropped: it tracks
#    avg_daily_km (corr 0.88), so it would only count the same signal twice.
#
# Method: compare the two groups column by column, keep the columns that separate them and are
# not duplicates of a stronger one, then score each car 0-100 as a weighted average of its
# percentile rank in those columns (weights follow each column's correlation with broke_down).
# No machine learning. With only 120 cars and 26 breakdowns the score is a rough ranking aid.

import pandas as pd

HISTORY_FILE = "fleet_history.csv"
TARGET = "broke_down"
FEATURES = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
MIN_CORRELATION = 0.2     # weaker columns do not separate the two groups
MAX_OVERLAP = 0.8         # columns this similar to a stronger one are duplicates


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Return the mean of each column for cars that broke down vs. those that did not."""
    table = df.groupby(TARGET)[FEATURES].mean().T
    table.columns = ["ok_mean", "broke_mean"]
    table["correlation"] = df[FEATURES].corrwith(df[TARGET])
    return table.round(2)


def pick_features(df: pd.DataFrame) -> dict[str, float]:
    """Return {column: weight} for columns that separate the groups, weights summing to 1."""
    corr = df[FEATURES].corrwith(df[TARGET])
    chosen: list[str] = []
    for col in corr.abs().sort_values(ascending=False).index:
        if corr[col] < MIN_CORRELATION:
            continue                                  # no (or wrong-way) link to breakdowns
        if any(abs(df[col].corr(df[kept])) > MAX_OVERLAP for kept in chosen):
            continue                                  # duplicate of a stronger column
        chosen.append(col)
    total = sum(corr[col] for col in chosen)
    return {col: float(corr[col] / total) for col in chosen}


def add_risk_score(df: pd.DataFrame, weights: dict[str, float]) -> pd.DataFrame:
    """Add a 0-100 risk_score: weighted percentile rank of each chosen column."""
    score = sum(df[col].rank(pct=True) * w for col, w in weights.items())
    out = df.copy()
    out["risk_score"] = (score * 100).round(0).astype(int)
    return out


def main() -> None:
    """Load the history, show what separates breakdowns, and print cars by risk."""
    df = pd.read_csv(HISTORY_FILE)

    print(f"{len(df)} cars, {int(df[TARGET].sum())} broke down\n")
    print("Group comparison (what separates cars that broke down?):")
    print(compare_groups(df), "\n")

    weights = pick_features(df)
    print("Used in the risk score:", {c: round(w, 2) for c, w in weights.items()}, "\n")

    ranked = add_risk_score(df, weights).sort_values("risk_score", ascending=False)

    top = ranked.head(len(ranked) // 4)               # check: do high scores really break down?
    print(f"Breakdown rate, top 25% by risk: {top[TARGET].mean():.0%}; "
          f"rest: {ranked.drop(top.index)[TARGET].mean():.0%}\n")

    print("Cars ranked by risk (highest first):")
    print(ranked[["car_id", "risk_score", "km_since_service", "avg_daily_km", TARGET]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
