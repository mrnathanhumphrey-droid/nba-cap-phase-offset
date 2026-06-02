"""Fire Path C under pre-reg lock SHA 93171e9.

Single batch:
  A. Per-team CCF on (delta_dead_money_share, delta_net_rating) at lags 0-4
  B. Stack across teams + bootstrap median peak lag
  C. Two-way fixed effects (team + season) OLS on net_rating ~ sum_k beta_k * dead_money_share[t-k]
  D. Unexpected-vs-expected subsample CCF + FE comparison
  E. Path B regime indicator re-fit under FE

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
FIG = ROOT / "figures"

DM_PATH = DATA / "dead_money_panel.csv"
NR_PATH = DATA / "team_net_rating_panel.csv"
SRS_PATH = DATA / "team_srs_panel_2012_2014.csv"
EVENTS_A = DATA / "clearance_events_path_a.csv"
EVENTS_B = DATA / "clearance_events_path_b_additions.csv"
REGIME = DATA / "event_regime_classification.csv"
UNEXP = DATA / "event_unexpected_expected_classification.csv"

LAGS = [0, 1, 2, 3, 4]


def season_to_year(season):
    """'2018-19' -> 2018"""
    return int(season.split("-")[0])


def main():
    dm = pd.read_csv(DM_PATH)
    nr = pd.read_csv(NR_PATH)[["season", "team_abbr", "net_rating"]]
    srs = pd.read_csv(SRS_PATH)[["season", "team_abbr", "srs"]]
    srs.columns = ["season", "team_abbr", "net_rating"]
    metric = pd.concat([nr, srs], ignore_index=True)
    metric = metric.dropna(subset=["net_rating"])
    metric = metric.drop_duplicates(subset=["season", "team_abbr"])

    panel = dm.merge(metric, on=["season", "team_abbr"], how="left")
    panel["year"] = panel["season"].apply(season_to_year)
    panel = panel.sort_values(["team_abbr", "year"]).reset_index(drop=True)
    print(f"Panel rows: {len(panel)}; with metric: {panel['net_rating'].notna().sum()}")

    # === A. Per-team CCF ===
    per_team_ccf = {}
    per_team_peak_lag = {}
    for team, g in panel.groupby("team_abbr"):
        g = g.sort_values("year").dropna(subset=["net_rating", "dead_money_share"])
        if len(g) < 6:
            continue
        dm_diff = g["dead_money_share"].diff().dropna().values
        nr_diff = g["net_rating"].diff().dropna().values
        # Need aligned series
        n = min(len(dm_diff), len(nr_diff))
        dm_diff = dm_diff[:n]
        nr_diff = nr_diff[:n]
        ccfs = {}
        for k in LAGS:
            if n - k < 3:
                ccfs[k] = np.nan
                continue
            x = dm_diff[: n - k]
            y = nr_diff[k:]
            if len(x) < 3 or np.std(x) < 1e-9 or np.std(y) < 1e-9:
                ccfs[k] = np.nan
                continue
            r, _ = scistats.pearsonr(x, y)
            ccfs[k] = r
        per_team_ccf[team] = ccfs
        # Peak lag where CCF is most NEGATIVE (since dead money up should predict net rating down at the lag-to-recovery)
        # Actually for phase offset: we want lag where the inverse correlation is strongest
        # Higher dead money -> lower net rating that many seasons later
        # OR: where the recovery comes from = lag where decreasing dead money correlates with increasing net rating
        # Looking for max |corr|, but with sign expected NEGATIVE (high dead money predicts lower future net rating)
        valid_lags = {k: v for k, v in ccfs.items() if not np.isnan(v)}
        if not valid_lags:
            continue
        # Most negative = strongest "dead money predicts lower net rating" signal
        peak_k = min(valid_lags, key=lambda k: valid_lags[k])
        per_team_peak_lag[team] = peak_k

    per_team_df = pd.DataFrame(per_team_ccf).T.reset_index()
    per_team_df.columns = ["team_abbr"] + [f"ccf_lag_{k}" for k in LAGS]
    per_team_df["peak_lag_most_negative"] = per_team_df["team_abbr"].map(per_team_peak_lag)
    per_team_df.to_csv(DATA / "path_c_ccf_per_team.csv", index=False)
    print(f"\nPer-team CCF rows: {len(per_team_df)}")
    print(per_team_df.round(3).to_string(index=False))

    # === B. Stack CCF + bootstrap median peak lag ===
    print(f"\n=== Aggregate panel CCF ===")
    agg = {}
    for k in LAGS:
        col = f"ccf_lag_{k}"
        vals = per_team_df[col].dropna().values
        agg[k] = {
            "median": float(np.median(vals)) if len(vals) else float("nan"),
            "mean": float(np.mean(vals)) if len(vals) else float("nan"),
            "n": int(len(vals)),
        }
        print(f"  lag {k}: median CCF = {agg[k]['median']:+.3f}, n = {agg[k]['n']}")

    # Bootstrap CI on median peak lag
    rng = np.random.default_rng(20260602)
    B = 1000
    team_list = list(per_team_peak_lag.keys())
    boot_medians = []
    for _ in range(B):
        sample = rng.choice(team_list, size=len(team_list), replace=True)
        peaks = [per_team_peak_lag[t] for t in sample]
        boot_medians.append(np.median(peaks))
    median_peak_lag = float(np.median(list(per_team_peak_lag.values())))
    ci_lo, ci_hi = float(np.percentile(boot_medians, 2.5)), float(np.percentile(boot_medians, 97.5))
    print(f"\nMedian peak-lag (where CCF is most negative): {median_peak_lag}, "
          f"95% bootstrap CI: [{ci_lo}, {ci_hi}]")

    with open(DATA / "path_c_ccf_aggregate.json", "w") as f:
        json.dump({
            "lag_summary": {str(k): v for k, v in agg.items()},
            "median_peak_lag": median_peak_lag,
            "ci95_lo": ci_lo, "ci95_hi": ci_hi,
            "n_teams": len(per_team_peak_lag),
        }, f, indent=2)

    # === C. Two-way FE regression ===
    print("\n=== Two-way Fixed Effects Regression ===")
    fe_panel = panel.dropna(subset=["net_rating"]).copy()
    # Build lag features
    for k in LAGS:
        fe_panel[f"dm_share_lag{k}"] = fe_panel.groupby("team_abbr")["dead_money_share"].shift(k)
    fe_panel = fe_panel.dropna(subset=[f"dm_share_lag{k}" for k in LAGS])

    # Demean by team and season (two-way within transformation)
    fe_panel["nr_centered"] = fe_panel.groupby("team_abbr")["net_rating"].transform(lambda s: s - s.mean())
    fe_panel["nr_centered"] = fe_panel.groupby("season")["nr_centered"].transform(lambda s: s - s.mean())

    X_cols = [f"dm_share_lag{k}" for k in LAGS]
    for c in X_cols:
        fe_panel[c + "_c"] = fe_panel.groupby("team_abbr")[c].transform(lambda s: s - s.mean())
        fe_panel[c + "_c"] = fe_panel.groupby("season")[c + "_c"].transform(lambda s: s - s.mean())

    X = fe_panel[[c + "_c" for c in X_cols]].values
    X = np.column_stack([np.ones(len(X)), X])
    y = fe_panel["nr_centered"].values

    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    y_hat = X @ beta
    resid = y - y_hat
    n_obs, k_pars = X.shape

    # Cluster-robust SE on team
    cluster_ids = fe_panel["team_abbr"].values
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
    correction = (G / (G - 1)) * ((n - 1) / (n - k_pars))
    cov = correction * bread @ meat @ bread
    se = np.sqrt(np.diag(cov))
    t = beta / se
    from scipy.stats import t as student_t
    p = 2 * (1 - student_t.cdf(np.abs(t), df=G - 1))

    fe_results = pd.DataFrame({
        "term": ["intercept"] + X_cols,
        "beta": beta,
        "se_cluster_team": se,
        "t": t,
        "p": p,
    })
    fe_results.to_csv(DATA / "path_c_fe_regression.csv", index=False)
    print(fe_results.round(3).to_string(index=False))
    print(f"\nObservations: {n_obs}, clusters (teams): {G}")

    # === D. Unexpected vs expected split ===
    print("\n=== Unexpected vs Expected split (FE) ===")
    unexp_class = pd.read_csv(UNEXP)
    treated_teams_seasons = set(zip(unexp_class[unexp_class["unexp_or_exp"] == "unexpected"]["team_abbr"],
                                      unexp_class[unexp_class["unexp_or_exp"] == "unexpected"]["t_zero_season"]))
    print(f"Treated team-seasons (unexpected clearance): {len(treated_teams_seasons)}")

    # Per-team CCF restricted to unexp event teams vs control teams
    unexp_teams = set(t for t, s in treated_teams_seasons)
    exp_teams = set(unexp_class[unexp_class["unexp_or_exp"] == "expected"]["team_abbr"]) - unexp_teams
    print(f"Unexpected-classified teams: {sorted(unexp_teams)}")
    print(f"Expected-classified teams: {sorted(exp_teams)}")

    unexp_split_rows = []
    for k in LAGS:
        col = f"ccf_lag_{k}"
        u_vals = per_team_df[per_team_df["team_abbr"].isin(unexp_teams)][col].dropna()
        e_vals = per_team_df[per_team_df["team_abbr"].isin(exp_teams)][col].dropna()
        unexp_split_rows.append({
            "lag": k,
            "unexp_n": len(u_vals),
            "unexp_median_ccf": float(u_vals.median()) if len(u_vals) else float("nan"),
            "exp_n": len(e_vals),
            "exp_median_ccf": float(e_vals.median()) if len(e_vals) else float("nan"),
        })
    unexp_df = pd.DataFrame(unexp_split_rows)
    unexp_df.to_csv(DATA / "path_c_unexp_exp_split.csv", index=False)
    print(f"\nUnexp vs Exp median CCF by lag:")
    print(unexp_df.round(3).to_string(index=False))

    # === E. Path B regime indicator re-fit under FE ===
    print("\n=== Path B regime indicator re-fit ===")
    regime_df = pd.read_csv(REGIME)
    fs_sr = regime_df[regime_df["regime"].isin(["FS", "SR"])].copy()
    fs_sr["regime_sr"] = (fs_sr["regime"] == "SR").astype(int)
    # Net Rating at t+3 (a common peak-lag target) per event
    def metric_at_lag(team, t0, k):
        yr = season_to_year(t0) + k
        season = f"{yr}-{(yr + 1) % 100:02d}"
        c = panel[(panel["team_abbr"] == team) & (panel["season"] == season)]
        if len(c) == 0 or pd.isna(c.iloc[0]["net_rating"]):
            return np.nan
        return float(c.iloc[0]["net_rating"])

    fs_sr["nr_t3"] = fs_sr.apply(lambda r: metric_at_lag(r["team_abbr"], r["t_zero_season"], 3), axis=1)
    fs_sr["nr_tminus1"] = fs_sr.apply(lambda r: metric_at_lag(r["team_abbr"], r["t_zero_season"], -1), axis=1)
    fs_sr["nr_delta"] = fs_sr["nr_t3"] - fs_sr["nr_tminus1"]
    fs_sr["year"] = fs_sr["t_zero_season"].apply(season_to_year)
    fs_sr = fs_sr.dropna(subset=["nr_delta"])

    # Demean within team and within year
    fs_sr["nr_delta_c"] = fs_sr.groupby("team_abbr")["nr_delta"].transform(lambda s: s - s.mean())
    fs_sr["nr_delta_c"] = fs_sr.groupby("year")["nr_delta_c"].transform(lambda s: s - s.mean())
    fs_sr["regime_sr_c"] = fs_sr.groupby("team_abbr")["regime_sr"].transform(lambda s: s - s.mean())
    fs_sr["regime_sr_c"] = fs_sr.groupby("year")["regime_sr_c"].transform(lambda s: s - s.mean())

    if len(fs_sr) >= 3:
        X = np.column_stack([np.ones(len(fs_sr)), fs_sr["regime_sr_c"].values])
        y = fs_sr["nr_delta_c"].values
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        y_hat = X @ b
        r = y - y_hat
        sigma2 = (r @ r) / max(len(y) - 2, 1)
        cov_b = sigma2 * np.linalg.inv(X.T @ X)
        se_b = np.sqrt(np.diag(cov_b))
        t_b = b / se_b
        p_b = 2 * (1 - student_t.cdf(np.abs(t_b), df=max(len(y) - 2, 1)))
        path_b_rep = {
            "regime_sr_beta_under_fe": float(b[1]),
            "regime_sr_se": float(se_b[1]),
            "regime_sr_t": float(t_b[1]),
            "regime_sr_p": float(p_b[1]),
            "n_events": int(len(fs_sr)),
            "path_b_original_beta": 2.07,
            "retention_pct": float(100 * abs(b[1]) / 2.07),
        }
        print(json.dumps(path_b_rep, indent=2))
    else:
        path_b_rep = {"insufficient_data": True, "n": len(fs_sr)}
        print("Insufficient data for Path B FE replication")

    with open(DATA / "path_c_path_b_replication.json", "w") as f:
        json.dump(path_b_rep, f, indent=2)

    # === DISPOSITION ===
    print(f"\n=== DISPOSITION (pre-reg §4) ===")
    # Find most-negative-coef lag in FE
    fe_betas = fe_results[fe_results["term"].str.startswith("dm_share_lag")].copy()
    fe_betas["abs_beta"] = fe_betas["beta"].abs()
    largest_fe = fe_betas.sort_values("abs_beta", ascending=False).iloc[0]
    largest_lag = int(largest_fe["term"].split("lag")[1])
    largest_beta = float(largest_fe["beta"])
    largest_p = float(largest_fe["p"])
    print(f"FE largest |β| at lag {largest_lag}: β={largest_beta:+.2f}, p={largest_p:.4f}")
    print(f"Panel CCF median peak lag: {median_peak_lag}")
    if "regime_sr_beta_under_fe" in path_b_rep:
        retention = path_b_rep["retention_pct"]
        print(f"Path B regime indicator retention under FE: {retention:.0f}%")
    else:
        retention = float("nan")

    # Apply cascade
    disposition = None
    if largest_p < 0.05 and abs(largest_beta) >= 5 and 2 <= largest_lag <= 3 and not np.isnan(retention) and retention >= 50:
        disposition = "1_path_b_replicates_at_panel_with_fe"
    elif largest_p < 0.05 and 2 <= largest_lag <= 3 and not np.isnan(retention) and retention < 50:
        disposition = "2_phase_offset_confirmed_bimodality_walked_back"
    elif largest_p < 0.05 and 2 <= largest_lag <= 3:
        disposition = "4_phase_offset_is_rebuild_cycle_phase"
    elif median_peak_lag >= 4 or largest_p > 0.20:
        disposition = "5_phase_offset_doesnt_survive_panel"
    else:
        disposition = "6_inconclusive"

    print(f"\nSelected disposition: {disposition}")

    # === Plots ===
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    ax = axes[0]
    lags_x = LAGS
    medians = [agg[k]["median"] for k in lags_x]
    means = [agg[k]["mean"] for k in lags_x]
    ax.plot(lags_x, medians, color="#d62728", linewidth=2.5, marker="o", markersize=10,
             label=f"median across {len(per_team_peak_lag)} teams")
    ax.plot(lags_x, means, color="#1f77b4", linewidth=2, linestyle="--", marker="s",
             label="mean across teams")
    for team, ccfs in per_team_ccf.items():
        vals = [ccfs.get(k, np.nan) for k in lags_x]
        ax.plot(lags_x, vals, color="#cccccc", linewidth=0.5, alpha=0.5)
    ax.axhline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.7)
    ax.set_xlabel("Lag k (seasons)", fontsize=11)
    ax.set_ylabel("CCF: corr(Δdead_money_share[t], ΔNet_Rating[t+k])", fontsize=11)
    ax.set_title("Path C: Panel CCF\n(within-team longitudinal cross-correlation)",
                  fontsize=11, fontweight="bold")
    ax.set_xticks(lags_x)
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.5)

    ax = axes[1]
    fe_x = LAGS
    fe_y = [fe_results.loc[fe_results["term"] == f"dm_share_lag{k}", "beta"].iloc[0] for k in fe_x]
    fe_se_y = [fe_results.loc[fe_results["term"] == f"dm_share_lag{k}", "se_cluster_team"].iloc[0] for k in fe_x]
    fe_p_y = [fe_results.loc[fe_results["term"] == f"dm_share_lag{k}", "p"].iloc[0] for k in fe_x]
    ax.errorbar(fe_x, fe_y, yerr=[1.96 * s for s in fe_se_y], fmt="o-", color="#2ca02c",
                 capsize=4, markersize=8, linewidth=2)
    ax.axhline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.7)
    for i, (b, p, lag) in enumerate(zip(fe_y, fe_p_y, fe_x)):
        ax.text(lag, b + 1.5, f"β={b:.1f}\np={p:.2f}", ha="center", fontsize=8)
    ax.set_xlabel("Lag k (seasons)", fontsize=11)
    ax.set_ylabel("β: Net Rating change per +1 unit dead-money share at lag k", fontsize=11)
    ax.set_title("Path C: Two-way FE coefficients\n(team + season, cluster-robust SE)",
                  fontsize=11, fontweight="bold")
    ax.set_xticks(fe_x)
    ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.5)

    fig.suptitle(f"Path C disposition: {disposition}", fontsize=12, fontweight="bold")
    fig.text(0.02, 0.01, f"Pre-reg SHA 93171e9. Panel n={len(panel)}; teams n={len(per_team_peak_lag)}; FE obs n={n_obs}",
             fontsize=8, color="#666666")
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.savefig(FIG / "path_c_ccf_panel.png", dpi=180, bbox_inches="tight")
    plt.savefig(FIG / "path_c_fe_coefs.png", dpi=180, bbox_inches="tight")  # same fig, two filenames per spec
    print(f"\nWrote {FIG / 'path_c_ccf_panel.png'}")

    # Unexp-vs-exp overlay
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(unexp_df["lag"], unexp_df["unexp_median_ccf"], color="#d62728", linewidth=2.5,
             marker="o", markersize=10, label=f"Unexpected (n={unexp_df['unexp_n'].max()})")
    ax.plot(unexp_df["lag"], unexp_df["exp_median_ccf"], color="#1f77b4", linewidth=2.5,
             marker="s", markersize=10, label=f"Expected (n={unexp_df['exp_n'].max()})")
    ax.axhline(0, color="#444444", linestyle=":", linewidth=1, alpha=0.7)
    ax.set_xlabel("Lag k (seasons)", fontsize=11)
    ax.set_ylabel("Median CCF across team subsample", fontsize=11)
    ax.set_title("Path C: Unexpected vs Expected clearance — natural-treatment split",
                  fontsize=11, fontweight="bold")
    ax.legend(loc="best", fontsize=10)
    ax.set_xticks(LAGS)
    ax.grid(True, alpha=0.25, linestyle="--", linewidth=0.5)
    plt.tight_layout()
    plt.savefig(FIG / "path_c_unexp_exp_overlay.png", dpi=180, bbox_inches="tight")

    print(f"\n=== FINAL DISPOSITION: {disposition} ===")
    return disposition


if __name__ == "__main__":
    main()
