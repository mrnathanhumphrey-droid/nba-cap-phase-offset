"""Fire Path D under pre-reg lock 3a5af3c + allocation pre-fire ref 33f46d8.

Three regression specs:
  D-A: allocation-only effects on Delta_NR_lag3 with team + year FE
  D-B: regime + allocation (tests retention of Path B regime indicator)
  D-C: regime x allocation interactions

Cluster-robust SE on team. Pre-committed disposition cascade per pre-reg §2.5.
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
FIG = ROOT / "figures"

EVENTS_A = DATA / "clearance_events_path_a.csv"
EVENTS_B_ADD = DATA / "clearance_events_path_b_additions.csv"
REGIME = DATA / "event_regime_classification.csv"
ALLOC = DATA / "event_allocation_profile.csv"
NR_PATH = DATA / "team_net_rating_panel.csv"
SRS_PATH = DATA / "team_srs_panel_2012_2014.csv"

PATH_C_REGIME_BETA = 3.49  # from path_c_path_b_replication.json, benchmark for retention %


def season_to_year(s):
    return int(s.split("-")[0])


def season_at_offset(base, k):
    y = season_to_year(base) + k
    return f"{y}-{(y + 1) % 100:02d}"


def main():
    events = pd.concat([
        pd.read_csv(EVENTS_A),
        pd.read_csv(EVENTS_B_ADD),
    ], ignore_index=True)
    regime = pd.read_csv(REGIME)
    alloc = pd.read_csv(ALLOC)
    nr = pd.read_csv(NR_PATH)[["season", "team_abbr", "net_rating"]]
    srs = pd.read_csv(SRS_PATH)[["season", "team_abbr", "srs"]]
    srs.columns = ["season", "team_abbr", "net_rating"]
    metric = pd.concat([nr, srs], ignore_index=True).drop_duplicates(["season", "team_abbr"])

    df = events.merge(regime[["team_abbr", "t_zero_season", "regime"]],
                       on=["team_abbr", "t_zero_season"])
    df = df.merge(alloc[["team_abbr", "t_zero_season",
                          "did_star_ufa_within_2yrs",
                          "did_star_trade_within_2yrs",
                          "did_max_extension_within_2yrs"]],
                    on=["team_abbr", "t_zero_season"])
    print(f"Events with full data: {len(df)}")

    def lookup_nr(team, season):
        cell = metric[(metric["team_abbr"] == team) & (metric["season"] == season)]
        return float(cell.iloc[0]["net_rating"]) if len(cell) else np.nan

    df["nr_tminus1"] = df.apply(lambda r: lookup_nr(r["team_abbr"], season_at_offset(r["t_zero_season"], -1)), axis=1)
    df["nr_tplus3"] = df.apply(lambda r: lookup_nr(r["team_abbr"], season_at_offset(r["t_zero_season"], 3)), axis=1)
    df["delta_nr_lag3"] = df["nr_tplus3"] - df["nr_tminus1"]
    df["year"] = df["t_zero_season"].apply(season_to_year)
    df["regime_sr"] = (df["regime"] == "SR").astype(int)
    df = df.dropna(subset=["delta_nr_lag3"])
    print(f"After dropping missing delta_nr_lag3: {len(df)}")

    print("\nAllocation tag distribution:")
    print(df[["did_star_ufa_within_2yrs", "did_star_trade_within_2yrs",
               "did_max_extension_within_2yrs"]].sum().to_string())

    print("\nDelta_NR_lag3 by regime:")
    print(df.groupby("regime")["delta_nr_lag3"].agg(["count", "mean", "median"]).round(2).to_string())

    print("\nDelta_NR_lag3 by allocation tags (univariate):")
    for col in ["did_star_ufa_within_2yrs", "did_star_trade_within_2yrs", "did_max_extension_within_2yrs"]:
        g = df.groupby(col)["delta_nr_lag3"].agg(["count", "mean"]).round(2)
        print(f"  {col}:")
        print(g.to_string())

    # Two-way within transformation (team + year demeaning)
    def demean(s, by):
        return s - s.groupby(by).transform("mean")

    def two_way_demean(df, col):
        x = df[col].astype(float).values
        team_mean = df.groupby("team_abbr")[col].transform("mean").values
        year_mean = df.groupby("year")[col].transform("mean").values
        overall = x.mean()
        return x - team_mean - year_mean + overall

    df["delta_nr_lag3_c"] = two_way_demean(df, "delta_nr_lag3")

    def ols_with_cluster_se(X, y, cluster_ids, df_pars=None):
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        y_hat = X @ beta
        resid = y - y_hat
        n_obs, k_pars = X.shape
        clusters = np.unique(cluster_ids)
        bread = np.linalg.inv(X.T @ X)
        meat = np.zeros((k_pars, k_pars))
        for c in clusters:
            idx = cluster_ids == c
            u_c = resid[idx][:, None] * X[idx]
            s_c = u_c.sum(axis=0)[:, None]
            meat += s_c @ s_c.T
        G = len(clusters)
        n = n_obs
        correction = (G / max(G - 1, 1)) * ((n - 1) / max(n - k_pars, 1))
        cov = correction * bread @ meat @ bread
        se = np.sqrt(np.diag(cov))
        t = beta / np.where(se == 0, np.nan, se)
        df_eff = max(G - 1, 1)
        from scipy.stats import t as student_t
        p = 2 * (1 - student_t.cdf(np.abs(t), df=df_eff))
        return beta, se, t, p, n_obs, G

    print("\n=== SPEC D-A (allocation only with FE) ===")
    for col in ["did_star_ufa_within_2yrs", "did_star_trade_within_2yrs", "did_max_extension_within_2yrs"]:
        df[col + "_c"] = two_way_demean(df, col)
    X = df[[f"{c}_c" for c in ["did_star_ufa_within_2yrs", "did_star_trade_within_2yrs", "did_max_extension_within_2yrs"]]].values
    X = np.column_stack([np.ones(len(X)), X])
    y = df["delta_nr_lag3_c"].values
    cluster_ids = df["team_abbr"].values
    beta_a, se_a, t_a, p_a, n_a, G_a = ols_with_cluster_se(X, y, cluster_ids)
    spec_a = pd.DataFrame({
        "term": ["intercept", "did_star_ufa", "did_star_trade", "did_max_extension"],
        "beta": beta_a, "se": se_a, "t": t_a, "p": p_a,
    })
    spec_a.to_csv(DATA / "path_d_regression_spec_d_a.csv", index=False)
    print(spec_a.round(3).to_string(index=False))
    print(f"  n={n_a}, clusters (teams)={G_a}")

    print("\n=== SPEC D-B (regime + allocation with FE) ===")
    df["regime_sr_c"] = two_way_demean(df, "regime_sr")
    X = df[["regime_sr_c"] + [f"{c}_c" for c in ["did_star_ufa_within_2yrs", "did_star_trade_within_2yrs", "did_max_extension_within_2yrs"]]].values
    X = np.column_stack([np.ones(len(X)), X])
    beta_b, se_b, t_b, p_b, n_b, G_b = ols_with_cluster_se(X, y, cluster_ids)
    spec_b = pd.DataFrame({
        "term": ["intercept", "regime_sr", "did_star_ufa", "did_star_trade", "did_max_extension"],
        "beta": beta_b, "se": se_b, "t": t_b, "p": p_b,
    })
    spec_b.to_csv(DATA / "path_d_regression_spec_d_b.csv", index=False)
    print(spec_b.round(3).to_string(index=False))
    print(f"  n={n_b}")

    # Retention calculation
    regime_beta_d_b = float(spec_b[spec_b["term"] == "regime_sr"]["beta"].iloc[0])
    retention_pct = 100 * abs(regime_beta_d_b) / PATH_C_REGIME_BETA
    print(f"\nRegime indicator retention: |{regime_beta_d_b:.3f}| / {PATH_C_REGIME_BETA} = {retention_pct:.1f}%")

    print("\n=== SPEC D-C (regime x allocation interactions) ===")
    df["int_sr_star_ufa"] = df["regime_sr_c"] * df["did_star_ufa_within_2yrs_c"]
    df["int_sr_star_trade"] = df["regime_sr_c"] * df["did_star_trade_within_2yrs_c"]
    df["int_sr_star_ufa_c"] = two_way_demean(df, "int_sr_star_ufa")
    df["int_sr_star_trade_c"] = two_way_demean(df, "int_sr_star_trade")
    X = df[["regime_sr_c", "did_star_ufa_within_2yrs_c", "did_star_trade_within_2yrs_c",
             "did_max_extension_within_2yrs_c", "int_sr_star_ufa_c", "int_sr_star_trade_c"]].values
    X = np.column_stack([np.ones(len(X)), X])
    beta_c, se_c, t_c, p_c, n_c, G_c = ols_with_cluster_se(X, y, cluster_ids)
    spec_c = pd.DataFrame({
        "term": ["intercept", "regime_sr", "did_star_ufa", "did_star_trade", "did_max_extension",
                  "int_sr_x_star_ufa", "int_sr_x_star_trade"],
        "beta": beta_c, "se": se_c, "t": t_c, "p": p_c,
    })
    spec_c.to_csv(DATA / "path_d_regression_spec_d_c.csv", index=False)
    print(spec_c.round(3).to_string(index=False))
    print(f"  n={n_c}")

    # === DISPOSITION ===
    print("\n=== DISPOSITION (pre-reg §2.5) ===")
    star_ufa_beta = float(spec_a[spec_a["term"] == "did_star_ufa"]["beta"].iloc[0])
    star_ufa_p = float(spec_a[spec_a["term"] == "did_star_ufa"]["p"].iloc[0])
    star_trade_beta = float(spec_a[spec_a["term"] == "did_star_trade"]["beta"].iloc[0])
    star_trade_p = float(spec_a[spec_a["term"] == "did_star_trade"]["p"].iloc[0])
    max_ext_beta = float(spec_a[spec_a["term"] == "did_max_extension"]["beta"].iloc[0])
    max_ext_p = float(spec_a[spec_a["term"] == "did_max_extension"]["p"].iloc[0])
    print(f"Spec D-A coefs (allocation-only): star_ufa β={star_ufa_beta:+.2f} p={star_ufa_p:.3f}, "
          f"star_trade β={star_trade_beta:+.2f} p={star_trade_p:.3f}, "
          f"max_ext β={max_ext_beta:+.2f} p={max_ext_p:.3f}")
    print(f"Spec D-B regime retention: {retention_pct:.1f}%")

    any_alloc_sig_p10 = any(p < 0.10 for p in [star_ufa_p, star_trade_p, max_ext_p])
    star_ufa_dominant = star_ufa_beta > 0 and star_ufa_p < 0.05 and star_ufa_beta >= 5
    star_trade_dominant = star_trade_beta > 0 and star_trade_p < 0.05 and star_trade_beta >= 5
    multi_alloc_pos = sum(b > 0 and p < 0.05 for b, p in [(star_ufa_beta, star_ufa_p),
                                                           (star_trade_beta, star_trade_p),
                                                           (max_ext_beta, max_ext_p)]) >= 2

    disp = None
    explains_clauses = []
    if retention_pct < 25 and any_alloc_sig_p10:
        explains_clauses.append("1_allocation_fully_explains_regime")
    elif 25 <= retention_pct < 75 and any_alloc_sig_p10:
        explains_clauses.append("2_allocation_partially_explains_regime")
    elif retention_pct >= 75:
        explains_clauses.append("3_allocation_does_not_explain_regime")

    mechanism_clauses = []
    if star_ufa_dominant:
        mechanism_clauses.append("4_star_ufa_is_mechanism")
    if star_trade_dominant:
        mechanism_clauses.append("5_star_trade_is_mechanism")
    if multi_alloc_pos:
        mechanism_clauses.append("6_multiple_mechanisms_additive")

    if not explains_clauses and not mechanism_clauses:
        disp = ["7_inconclusive"]
    else:
        disp = explains_clauses + mechanism_clauses

    print(f"\nSelected disposition(s): {disp}")

    # Plots
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    ax = axes[0]
    spec_a_no_int = spec_a[spec_a["term"] != "intercept"]
    spec_b_no_int = spec_b[spec_b["term"] != "intercept"]
    x_pos = np.arange(len(spec_a_no_int))
    width = 0.35
    ax.bar(x_pos - width/2, spec_a_no_int["beta"], width,
            yerr=1.96 * spec_a_no_int["se"], color="#1f77b4", alpha=0.85,
            edgecolor="black", label="Spec D-A (allocation only)", capsize=4)
    # match terms
    b_matched = [spec_b_no_int[spec_b_no_int["term"] == t]["beta"].iloc[0] if t in spec_b_no_int["term"].values else np.nan
                  for t in spec_a_no_int["term"]]
    se_matched = [spec_b_no_int[spec_b_no_int["term"] == t]["se"].iloc[0] if t in spec_b_no_int["term"].values else np.nan
                  for t in spec_a_no_int["term"]]
    ax.bar(x_pos + width/2, b_matched, width,
            yerr=1.96 * np.array(se_matched), color="#ff7f0e", alpha=0.85,
            edgecolor="black", label="Spec D-B (with regime)", capsize=4)
    ax.axhline(0, color="#444444", linestyle=":", linewidth=1)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(spec_a_no_int["term"], rotation=15, ha="right", fontsize=9)
    ax.set_ylabel("β: Δ Net Rating (t+3 - t-1)", fontsize=11)
    ax.set_title("Path D — allocation coefficient bars\n(95% CI cluster-robust)",
                  fontsize=11, fontweight="bold")
    ax.legend(loc="best", fontsize=9)
    ax.grid(True, alpha=0.25, axis="y", linestyle="--", linewidth=0.5)

    ax = axes[1]
    ax.bar(["Path C (FE only)", "Path D-B (+ allocation)"],
            [PATH_C_REGIME_BETA, regime_beta_d_b],
            color=["#1f77b4", "#ff7f0e"], alpha=0.85, edgecolor="black")
    ax.axhline(0, color="#444444", linestyle=":", linewidth=1)
    ax.set_ylabel("Regime indicator β (SR vs FS)", fontsize=11)
    ax.set_title(f"Regime indicator retention under allocation controls\n(retention = {retention_pct:.0f}%)",
                  fontsize=11, fontweight="bold")
    for i, v in enumerate([PATH_C_REGIME_BETA, regime_beta_d_b]):
        ax.text(i, v + 0.15, f"β={v:.2f}", ha="center", fontsize=10, fontweight="bold")
    ax.grid(True, alpha=0.25, axis="y", linestyle="--", linewidth=0.5)

    fig.suptitle(f"Path D disposition: {disp}", fontsize=12, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(FIG / "path_d_allocation_coefs.png", dpi=180, bbox_inches="tight")
    plt.savefig(FIG / "path_d_regime_retention.png", dpi=180, bbox_inches="tight")
    print(f"Wrote {FIG / 'path_d_allocation_coefs.png'}")

    # Save disposition selection JSON
    with open(DATA / "path_d_retention.json", "w") as f:
        json.dump({
            "path_c_regime_beta_benchmark": PATH_C_REGIME_BETA,
            "spec_d_b_regime_beta": regime_beta_d_b,
            "retention_pct": retention_pct,
            "star_ufa_beta_d_a": star_ufa_beta,
            "star_ufa_p_d_a": star_ufa_p,
            "star_trade_beta_d_a": star_trade_beta,
            "star_trade_p_d_a": star_trade_p,
            "max_ext_beta_d_a": max_ext_beta,
            "max_ext_p_d_a": max_ext_p,
            "selected_disposition": disp,
        }, f, indent=2)

    print(f"\n=== FINAL DISPOSITION: {disp} ===")


if __name__ == "__main__":
    main()
