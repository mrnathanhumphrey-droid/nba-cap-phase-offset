"""Fire Path B under pre-reg lock SHA 3a9547a.

Single batch: expanded event-study + bimodality split + KS test + OLS partial-out.
No re-runs.
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats as scistats

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("D:/NBA_Cap_Phase")
DATA = ROOT / "data"
FIGURES = ROOT / "figures"

EVENTS_A = DATA / "clearance_events_path_a.csv"
EVENTS_B = DATA / "clearance_events_path_b_additions.csv"
REGIME = DATA / "event_regime_classification.csv"
CONTROLS = DATA / "event_controls.csv"
PANEL_NR = DATA / "team_net_rating_panel.csv"      # 2015-16 onward, Net Rating
PANEL_SRS = DATA / "team_srs_panel_2012_2014.csv"  # 2012-13 to 2014-15, SRS

OUT_PER_EVENT = DATA / "event_study_path_b_per_event.csv"
OUT_AGG = DATA / "event_study_path_b_aggregate.csv"
OUT_REGIME_AGG = DATA / "event_study_path_b_aggregate_by_regime.csv"
OUT_OLS = DATA / "path_b_partial_out_ols.csv"
OUT_KS = DATA / "path_b_ks_test.json"
OUT_FIG_EVENT = FIGURES / "event_study_path_b.png"
OUT_FIG_HIST = FIGURES / "peak_lag_histogram_path_b.png"
OUT_FIG_COEFS = FIGURES / "partial_out_coefs.png"

LAGS = list(range(-2, 5))


def season_at_offset(base: str, offset: int) -> str:
    y = int(base.split("-")[0])
    new_y = y + offset
    return f"{new_y}-{(new_y + 1) % 100:02d}"


def load_metric_panel():
    """Load Net Rating panel + SRS backfill, return wide lookup keyed by (team_abbr, season)."""
    nr = pd.read_csv(PANEL_NR)[["season", "team_abbr", "net_rating", "w_pct"]]
    nr["metric_source"] = "net_rating"
    nr["metric_value"] = nr["net_rating"]

    if PANEL_SRS.exists():
        srs = pd.read_csv(PANEL_SRS)[["season", "team_abbr", "srs"]]
        srs["metric_source"] = "srs_bref"
        srs["metric_value"] = srs["srs"]
        srs["net_rating"] = np.nan
        srs["w_pct"] = np.nan
        combined = pd.concat([nr, srs[["season", "team_abbr", "net_rating", "w_pct",
                                         "metric_source", "metric_value"]]], ignore_index=True)
    else:
        combined = nr
    return combined


def main():
    events_a = pd.read_csv(EVENTS_A)
    events_b = pd.read_csv(EVENTS_B)
    events = pd.concat([events_a, events_b], ignore_index=True)
    print(f"Total events: {len(events)} (Path A: {len(events_a)}, Path B additions: {len(events_b)})")

    regime = pd.read_csv(REGIME)
    controls = pd.read_csv(CONTROLS)
    panel = load_metric_panel()
    print(f"Panel coverage: {sorted(panel['season'].unique())}")

    # Merge regime + controls into events
    events = events.merge(
        regime[["team_abbr", "t_zero_season", "regime"]],
        on=["team_abbr", "t_zero_season"], how="left",
    )
    events = events.merge(
        controls[["team_abbr", "t_zero_season", "coach_tenure_at_t0",
                   "gm_tenure_at_t0", "lottery_position_at_tminus1"]],
        on=["team_abbr", "t_zero_season"], how="left",
    )
    print(f"\nRegime distribution: {events['regime'].value_counts(dropna=False).to_dict()}")

    # Per-event per-lag extraction
    rows = []
    for _, ev in events.iterrows():
        team = ev["team_abbr"]
        t0 = ev["t_zero_season"]
        for k in LAGS:
            season = season_at_offset(t0, k)
            cell = panel[(panel["team_abbr"] == team) & (panel["season"] == season)]
            if len(cell) == 0:
                metric = np.nan
                source = None
            else:
                metric = float(cell.iloc[0]["metric_value"])
                source = cell.iloc[0]["metric_source"]
            rows.append({
                "team_abbr": team,
                "t_zero_season": t0,
                "regime": ev.get("regime"),
                "mechanism": ev.get("mechanism"),
                "lag": k,
                "season_at_lag": season,
                "metric_value": metric,
                "metric_source": source,
                "coach_tenure_at_t0": ev.get("coach_tenure_at_t0"),
                "gm_tenure_at_t0": ev.get("gm_tenure_at_t0"),
                "lottery_position_at_tminus1": ev.get("lottery_position_at_tminus1"),
            })

    per_event = pd.DataFrame(rows)
    per_event.to_csv(OUT_PER_EVENT, index=False)
    print(f"Wrote {OUT_PER_EVENT}: {len(per_event)} rows")

    # Aggregate by lag (full panel)
    agg = per_event.groupby("lag").agg(
        n_events=("metric_value", lambda s: s.notna().sum()),
        mean_metric=("metric_value", "mean"),
        median_metric=("metric_value", "median"),
        q25_metric=("metric_value", lambda s: s.quantile(0.25)),
        q75_metric=("metric_value", lambda s: s.quantile(0.75)),
    ).reset_index()
    agg.to_csv(OUT_AGG, index=False)
    print(f"\nFull-panel aggregate by lag:")
    print(agg.round(3).to_string(index=False))

    # Aggregate per regime
    regime_agg = per_event.groupby(["regime", "lag"]).agg(
        n_events=("metric_value", lambda s: s.notna().sum()),
        mean_metric=("metric_value", "mean"),
        median_metric=("metric_value", "median"),
        q25_metric=("metric_value", lambda s: s.quantile(0.25)),
        q75_metric=("metric_value", lambda s: s.quantile(0.75)),
    ).reset_index()
    regime_agg.to_csv(OUT_REGIME_AGG, index=False)
    print(f"\nPer-regime aggregate (mean metric by lag):")
    pivot = regime_agg.pivot(index="lag", columns="regime", values="mean_metric").round(3)
    print(pivot.to_string())

    # Per-event peak lag in [0,4]
    post = per_event[per_event["lag"].between(0, 4)].copy()
    peaks = (
        post.dropna(subset=["metric_value"])
        .sort_values(["team_abbr", "t_zero_season", "lag"])
        .groupby(["team_abbr", "t_zero_season"])
        .apply(lambda g: g.loc[g["metric_value"].idxmax(), "lag"], include_groups=False)
        .reset_index(name="peak_lag")
    )
    peaks = peaks.merge(events[["team_abbr", "t_zero_season", "regime"]],
                          on=["team_abbr", "t_zero_season"], how="left")
    peaks.to_csv(DATA / "event_study_path_b_peak_lags.csv", index=False)

    print(f"\nFull-panel peak-lag distribution:")
    print(peaks["peak_lag"].value_counts().sort_index().to_string())
    print(f"Median peak lag (full panel): {peaks['peak_lag'].median()}")

    print(f"\nPer-regime peak-lag distribution:")
    for r in ("FS", "SR", "Hybrid"):
        rs = peaks[peaks["regime"] == r]
        print(f"  {r} (n={len(rs)}): " + rs["peak_lag"].value_counts().sort_index().to_dict().__str__() +
              f", median={rs['peak_lag'].median() if len(rs) else 'n/a'}")

    # KS test: FS vs SR peak-lag distributions
    fs_peaks = peaks[peaks["regime"] == "FS"]["peak_lag"].values
    sr_peaks = peaks[peaks["regime"] == "SR"]["peak_lag"].values
    if len(fs_peaks) >= 2 and len(sr_peaks) >= 2:
        ks_stat, ks_p = scistats.ks_2samp(fs_peaks, sr_peaks)
        print(f"\nKS test FS vs SR peak-lag: ks_stat={ks_stat:.4f}, p={ks_p:.4f}")
    else:
        ks_stat, ks_p = float("nan"), float("nan")
        print(f"\nKS test: insufficient samples (FS n={len(fs_peaks)}, SR n={len(sr_peaks)})")

    with open(OUT_KS, "w") as f:
        json.dump({
            "ks_stat": float(ks_stat),
            "ks_p": float(ks_p),
            "n_fs": int(len(fs_peaks)),
            "n_sr": int(len(sr_peaks)),
            "fs_peaks": [int(x) for x in fs_peaks],
            "sr_peaks": [int(x) for x in sr_peaks],
        }, f, indent=2)

    # OLS partial-out: peak_lag ~ regime_indicator(SR=1) + coach_tenure + gm_tenure + lottery_position
    # Build the regression dataset
    peaks_with_controls = peaks.merge(
        controls[["team_abbr", "t_zero_season", "coach_tenure_at_t0",
                   "gm_tenure_at_t0", "lottery_position_at_tminus1"]],
        on=["team_abbr", "t_zero_season"], how="left",
    )
    # Only FS and SR for clean binary indicator (Hybrid + others as separate / excluded)
    fs_sr_only = peaks_with_controls[peaks_with_controls["regime"].isin(["FS", "SR"])].copy()
    fs_sr_only["regime_sr"] = (fs_sr_only["regime"] == "SR").astype(int)

    # OLS via numpy
    X_cols = ["regime_sr", "coach_tenure_at_t0", "gm_tenure_at_t0", "lottery_position_at_tminus1"]
    X = fs_sr_only[X_cols].astype(float).values
    X = np.column_stack([np.ones(len(X)), X])  # intercept
    y = fs_sr_only["peak_lag"].astype(float).values
    if len(y) >= len(X_cols) + 2:
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        y_hat = X @ beta
        resid = y - y_hat
        n, k = X.shape
        sigma2 = (resid @ resid) / (n - k)
        cov = sigma2 * np.linalg.inv(X.T @ X)
        se = np.sqrt(np.diag(cov))
        t_stat = beta / se
        from scipy.stats import t as student_t
        p_vals = 2 * (1 - student_t.cdf(np.abs(t_stat), df=n - k))
        # CI95
        t_crit = student_t.ppf(0.975, df=n - k)
        ci_lo = beta - t_crit * se
        ci_hi = beta + t_crit * se

        ols_df = pd.DataFrame({
            "term": ["intercept"] + X_cols,
            "beta": beta,
            "se": se,
            "t": t_stat,
            "p": p_vals,
            "ci95_lo": ci_lo,
            "ci95_hi": ci_hi,
        })
        ols_df.to_csv(OUT_OLS, index=False)
        print(f"\nOLS coefficients (peak_lag ~ regime + controls), n={n}:")
        print(ols_df.round(3).to_string(index=False))
    else:
        print(f"\nOLS skipped: insufficient n={len(y)} vs {len(X_cols)+1} params")
        ols_df = pd.DataFrame()

    # --- DISPOSITIONS per pre-reg §2.6 ---
    print(f"\n=== Disposition selection (pre-reg §2.6) ===")
    full_median_peak = peaks["peak_lag"].median()
    print(f"Full-panel median peak lag: {full_median_peak}")
    print(f"KS test p: {ks_p}")
    if len(ols_df):
        regime_beta_row = ols_df[ols_df["term"] == "regime_sr"].iloc[0]
        regime_beta = regime_beta_row["beta"]
        regime_p = regime_beta_row["p"]
    else:
        regime_beta = float("nan")
        regime_p = float("nan")
    print(f"Regime indicator beta: {regime_beta:.3f}, p={regime_p:.4f}")

    # Apply cascade
    fs_count = (peaks["regime"] == "FS").sum()
    sr_count = (peaks["regime"] == "SR").sum()
    bimodal_evidence = ks_p < 0.05 if not np.isnan(ks_p) else False
    regime_survives = abs(regime_beta) >= 1.0 and regime_p < 0.10 if not np.isnan(regime_beta) else False
    regime_collapses = abs(regime_beta) < 0.5 or regime_p > 0.20 if not np.isnan(regime_beta) else False

    disposition = None
    if full_median_peak == 4 or (peaks["peak_lag"].std() < 0.5 and full_median_peak >= 4):
        disposition = "4_phase_offset_collapsed"
    elif full_median_peak <= 1:
        disposition = "5_bucket_1_dominance"
    elif bimodal_evidence and regime_survives:
        disposition = "1_confirmed_and_bimodal"
    elif bimodal_evidence and regime_collapses:
        disposition = "3_bimodal_but_tank_cycle_driven"
    elif not bimodal_evidence and 2 <= full_median_peak <= 3:
        disposition = "2_confirmed_unimodal"
    else:
        disposition = "6_inconclusive"

    print(f"\nSelected disposition: {disposition}")

    # --- Plots ---
    # Full event-study plot
    fig, ax = plt.subplots(figsize=(10, 6))
    for (team, t0), g in per_event.groupby(["team_abbr", "t_zero_season"]):
        g = g.sort_values("lag")
        ax.plot(g["lag"], g["metric_value"], color="#cccccc", linewidth=0.6, alpha=0.45, zorder=1)
    ax.plot(agg["lag"], agg["mean_metric"], color="#1f77b4", linewidth=2.5,
             marker="o", markersize=8, label=f"mean (full panel n={len(events)})", zorder=3)
    ax.plot(agg["lag"], agg["median_metric"], color="#d62728", linewidth=2, linestyle="--",
             marker="s", markersize=6, label="median", zorder=3)
    ax.fill_between(agg["lag"], agg["q25_metric"], agg["q75_metric"],
                     color="#1f77b4", alpha=0.15, label="IQR (25-75)")
    # Per-regime mean curves
    for regime_name, color in (("FS", "#2ca02c"), ("SR", "#ff7f0e"), ("Hybrid", "#9467bd")):
        sub = regime_agg[regime_agg["regime"] == regime_name]
        if len(sub):
            ax.plot(sub["lag"], sub["mean_metric"], color=color, linewidth=2,
                     marker="^", markersize=7,
                     label=f"{regime_name} mean (n={(events['regime']==regime_name).sum()})")
    ax.axvline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.7)
    ax.axhline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.5)
    ax.set_xlabel("Lag from clearance event (seasons)", fontsize=11)
    ax.set_ylabel("Net Rating (or SRS for pre-2015)", fontsize=11)
    ax.set_title(
        f"Path B: NBA dead-money clearance event study (n={len(events)} events, 2013-2022)\n"
        f"Mean metric centered at t=0 with per-regime overlay",
        fontsize=11, fontweight="bold",
    )
    ax.legend(loc="upper left", fontsize=9, framealpha=0.92)
    ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.5)
    fig.text(0.02, 0.01,
             f"Pre-reg SHA 3a9547a. Disposition: {disposition}. KS p={ks_p:.3f}, regime β={regime_beta:.2f} (p={regime_p:.3f}).",
             fontsize=7, color="#666666")
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(OUT_FIG_EVENT, dpi=180, bbox_inches="tight")
    print(f"\nWrote {OUT_FIG_EVENT}")

    # Peak-lag histogram by regime
    fig, ax = plt.subplots(figsize=(10, 6))
    width = 0.27
    lags_x = np.array([0, 1, 2, 3, 4])
    for i, (regime_name, color) in enumerate((("FS", "#2ca02c"), ("SR", "#ff7f0e"), ("Hybrid", "#9467bd"))):
        rs = peaks[peaks["regime"] == regime_name]
        counts = rs["peak_lag"].value_counts().reindex(lags_x, fill_value=0)
        bars = ax.bar(lags_x + (i - 1) * width, counts.values, width,
                       color=color, alpha=0.8, edgecolor="black",
                       label=f"{regime_name} (n={len(rs)}, median={rs['peak_lag'].median() if len(rs) else 'na'})")
        for b, n in zip(bars, counts.values):
            if n > 0:
                ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.05, str(int(n)),
                        ha="center", fontsize=8)
    ax.axvline(full_median_peak, color="#d62728", linestyle="--", linewidth=2,
                label=f"full-panel median = {full_median_peak:.1f}")
    ax.set_xticks(lags_x)
    ax.set_xlabel("Peak-metric lag k (seasons after clearance)", fontsize=11)
    ax.set_ylabel("Count of events", fontsize=11)
    ax.set_title(f"Per-event peak-lag distribution split by regime (KS p={ks_p:.4f})",
                  fontsize=11, fontweight="bold")
    ax.legend(loc="upper left", fontsize=9, framealpha=0.92)
    ax.grid(True, alpha=0.25, axis="y", linestyle="--", linewidth=0.5)
    plt.tight_layout()
    plt.savefig(OUT_FIG_HIST, dpi=180, bbox_inches="tight")
    print(f"Wrote {OUT_FIG_HIST}")

    # OLS coefficient plot
    if len(ols_df):
        fig, ax = plt.subplots(figsize=(9, 5))
        non_intercept = ols_df[ols_df["term"] != "intercept"]
        y_pos = np.arange(len(non_intercept))[::-1]
        ax.errorbar(non_intercept["beta"], y_pos,
                     xerr=[non_intercept["beta"] - non_intercept["ci95_lo"],
                           non_intercept["ci95_hi"] - non_intercept["beta"]],
                     fmt="o", color="#1f77b4", capsize=4, markersize=8)
        ax.axvline(0, color="#444444", linestyle="--", linewidth=1, alpha=0.7)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(non_intercept["term"].tolist())
        ax.set_xlabel("Coefficient (peak_lag units)", fontsize=11)
        ax.set_title("Path B: OLS partial-out coefficients (peak_lag ~ regime + controls)",
                      fontsize=11, fontweight="bold")
        ax.grid(True, alpha=0.25, axis="x", linestyle="--", linewidth=0.5)
        for i, (_, row) in enumerate(non_intercept.iterrows()):
            ax.text(row["beta"] + 0.15, y_pos[i], f"β={row['beta']:.2f}, p={row['p']:.3f}",
                     fontsize=9, va="center")
        plt.tight_layout()
        plt.savefig(OUT_FIG_COEFS, dpi=180, bbox_inches="tight")
        print(f"Wrote {OUT_FIG_COEFS}")

    print(f"\n=== Final disposition: {disposition} ===")
    return disposition


if __name__ == "__main__":
    main()
