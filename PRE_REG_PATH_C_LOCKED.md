# Pre-Registration — Path C: Full Panel CCF with Fixed Effects + Unexpected/Expected Split

## Rigorous follow-up to Path B's confirmed-bimodal disposition

**Date filed:** 2026-06-02
**Filed before:** any panel CCF compute on team-seasons beyond Path B's 30 event cohort. Path B's disposition 1 result (median peak lag 2.5, FS vs SR KS p=0.0487, regime β=2.07 p=0.023) is visible. Path C's full-panel CCF + fixed effects + unexpected/expected clearance split results have not been computed.
**Status:** Sports-corpus-grade exploration pre-registration, locked methodology with pre-committed dispositions. Same ceremony weight as Path B; the discipline shape carries over.
**Prior commits in lock chain:** `3a9547a` (Path B pre-reg), `8bf86ee` (SHA_LOCK Path B), `aea273d` (Path B fire results).
**Author:** Claude Code (claude-opus-4-7[1m]).

---

## 1. Question

Path B's disposition 1 (confirmed bimodal) rests on:
- A hand-curated 30-event cohort (some selection-aware despite §2.7 mitigation effort)
- KS p=0.0487 (marginal)
- OLS regime β=+2.07, p=0.023 (with FS n=3)
- No team or season fixed effects (each event treated independently)

Path C tests whether the bimodal phase offset survives:
1. **Full-panel reach:** all 30 NBA franchises × all available seasons 2013-2024 (~360 team-seasons), not just the 30 selected events
2. **Team and season fixed effects:** partial out persistent team quality and league-wide era effects
3. **Unexpected-vs-expected clearance split** (Wilson's natural treatment group): events where dead money cleared via UNANTICIPATED mechanism (mid-contract trade where receiving team absorbed dead cap, stretch provision used, buyout) vs events where it cleared on schedule (contract expiration, planned tank-cycle dumps)
4. **Within-team longitudinal CCF:** compute the cross-correlation function of Δ(dead-money-share) against ΔNet-Rating at lags k ∈ {0,1,2,3,4} per team, stack across teams, report the distribution of peak lags

## 2. Data scope (locked)

### 2.1 Net Rating panel

Already complete from Path A+B:
- 2012-13 through 2014-15: b-ref Unadjusted_NRtg (supplementary panel, 90 rows)
- 2015-16 through 2024-25: nba_api NET_RATING (load-bearing, 300 rows)
- Total: 13 seasons × 30 teams = 390 team-seasons
- Stored at `data/team_net_rating_panel.csv` + `data/team_srs_panel_2012_2014.csv`

### 2.2 Dead-money historical panel

**This is the load-bearing new data acquisition.** Sources, in priority order:

1. **HoopsHype historical "dead money tracker" articles** (annual since 2014). Scraped per-year top-15 dead-money teams. Coverage: ~60% of team-seasons that had non-trivial dead money.
2. **Spotrac historical team cap pages.** Per-team-per-year salary breakdown. Coverage: 100% in principle, but Cloudflare protection limits scraping success.
3. **NBA Reference contract history articles.** Top-N dead money rankings per year. Coverage: same as HoopsHype.
4. **Hand-augmentation from explicit known events** (the 30 Path A+B clearance events provide known dead-money observations).

**Acquisition strategy locked at pre-reg time:**
- Attempt HoopsHype scrape first (priority 1). Polite delays, respect robots.txt.
- For team-seasons not captured by HoopsHype top-15 lists, code dead-money as `0` if no public record suggests otherwise. This is an underestimate, but symmetric across team-seasons (so the team and season fixed effects absorb the bias). Document as a known measurement constraint.
- The full dead-money panel is committed to `data/dead_money_panel.csv` at the fire commit (NOT before pre-reg lock — Path C's data acquisition is part of the fire, unlike Path B's pre-locked event additions).

### 2.3 Unexpected-vs-expected clearance classification

For the 30 events from Path A+B + any new events surfaced by the dead-money panel:

**Unexpected (treatment-eligible):**
- Mid-contract trade where the receiving team absorbed dead money or significant negative-value salary
- Stretch provision used (a player waived and salary spread over 2x+1 years)
- Buyout that materially reduced dead money carry (e.g., player accepts reduced settlement)
- Amnesty provision used (pre-2018 events)

**Expected (control):**
- Contract expiration on the originally-signed end-date
- Planned tank-cycle dump that was telegraphed ≥ 1 year in advance
- Trade where the receiving team's incoming salary was approximately equal to outgoing (no asymmetric dead-money transfer)

**Classification commitment:** the unexpected/expected tag is added to `data/event_unexpected_expected_classification.csv` BEFORE running any CCF or fixed-effects compute. This is the natural-treatment split per Wilson §2.

## 3. Analyses (locked)

### 3.1 Panel CCF

For each team, treat (dead_money_share_of_cap, net_rating) as parallel time series. Compute cross-correlation at lags k ∈ {0, 1, 2, 3, 4}:
```
CCF_team(k) = corr( Δ(dead_money_share)[s], Δ(net_rating)[s+k] )  for s in available seasons
```

Stack across teams, report:
- Median CCF(k) across teams at each lag k
- Distribution of per-team peak-lag (the k that maximizes CCF for each team)
- Bootstrap CI on the median peak lag (B=1,000 resamples of teams, seed 20260602)

Pre-committed dispositions on the median panel peak lag:
- k=0 or k=1: coincident mechanism. Path B's slow-rebuilder regime collapses under panel reach.
- k=2 or k=3: panel confirms Path B's multi-year rebuild lag.
- k=4: terminal-lag mode; phase offset doesn't materialize within 4-season window at panel scale.
- Flat / no peak: panel signal is noise; Path B's bimodality was a small-sample artifact.

### 3.2 Two-way fixed effects (team + season)

OLS regression specification (locked):
```
net_rating[team, season] = α_team + α_season + β_1 * dead_money_share_lag0[team, season]
                                              + β_2 * dead_money_share_lag1[team, season]
                                              + β_3 * dead_money_share_lag2[team, season]
                                              + β_4 * dead_money_share_lag3[team, season]
                                              + β_5 * dead_money_share_lag4[team, season]
                                              + ε
```

where `dead_money_share_lag_k` = the team's dead-money share of cap k seasons before this row. Pre-committed test: which lag's β coefficient has the largest absolute magnitude? That's the panel-FE-identified phase offset.

Reported with cluster-robust SEs (cluster on team) and 95% CI.

### 3.3 Unexpected-vs-expected split

Same CCF + FE regression run separately on:
- Subsample of team-seasons with unexpected clearance events (treatment)
- Subsample without (control)

Pre-committed test: does the phase offset differ between subsamples?
- **If the treatment subsample shows a CLEARER phase offset at the same lag** (tighter CI, larger β magnitude): supports a causal interpretation — the natural treatment carries marginal explanatory power beyond the tautological selection.
- **If the two subsamples show the same phase offset**: dead-money clearance is incidental; the phase offset is the rebuild-cycle phase, not a marginal effect of cap flexibility.
- **If the treatment subsample shows NO phase offset**: the static-graph correlation is pure selection; the longitudinal phase offset only exists when the team was already in a rebuild cycle.

### 3.4 Path B replication check

The same 30 Path B events are re-analyzed under the Path C panel + FE framework. The regime classification (FS/SR/Hybrid) and the regime indicator coefficient are re-fit with team + season FE. Pre-committed: if the regime indicator β changes by ≥ 50% (e.g., from +2.07 to < +1.0 or > +3.0) under the FE specification, Path B's headline is qualified as "marginal under panel-FE robustness."

## 4. Pre-committed dispositions (six-bucket cascade)

1. **"Path B replicates at panel scale with FE":** median panel peak lag ∈ [2, 3], FE β at lag 2-3 is significant (p<0.05) and large (|β| ≥ 5 NR-points per 10pp dead-money share), and the regime indicator from Path B retains ≥ 50% of its β under FE. Headline: "The dead-money phase offset is a structural property of NBA team performance, not a small-sample artifact. The 3-season rebuild lag is the load-bearing finding; the fast-spender / slow-rebuilder split is a real bimodality that survives panel-FE robustness."

2. **"Phase offset confirmed at panel scale but bimodality walked back":** median panel peak lag ∈ [2, 3], FE β significant, but Path B's regime indicator drops below 50% retention under FE. Headline: "The phase offset is real at panel scale, but the fast-spender / slow-rebuilder distinction does not survive panel-FE robustness — it was a Path-B-cohort selection effect."

3. **"Unexpected-vs-expected separation confirmed":** the treatment subsample (unexpected clearance) shows a CLEARER phase offset than the control. Headline: "Cap flexibility from unanticipated clearance carries marginal explanatory power beyond the tautological selection. This is the strongest causal evidence available without quasi-experimental designs."

4. **"Phase offset is the rebuild-cycle phase":** median panel peak lag ∈ [2, 3], but FE coefficient on lag 2-3 dead money is small or non-significant. Headline: "The phase offset is the rebuild-cycle phase, not a marginal effect of cap flexibility. Cap clearance is incidental; the timing is determined by the cycle phase, not by the clearance event itself."

5. **"Phase offset doesn't survive panel reach":** median panel peak lag = 4 (terminal) or no clear peak. Headline: "Path B's lag-3 median was a hand-curated cohort artifact. The dead-money phase offset does not exist at panel scale."

6. **"Inconclusive":** dispositions 1-5 not clearly satisfied. Report honestly, frame as exploratory.

## 5. Discipline guards

1. **Pre-reg lock event = this commit.** No CCF, FE regression, or unexpected/expected analysis fires before this SHA is recorded in `SHA_LOCK.txt`.
2. **Data acquisition is part of the fire, not pre-fire.** Unlike Path B (where event additions, regime, and controls were pre-locked), Path C's dead-money panel is the load-bearing new data. The acquisition method is locked at pre-reg time (HoopsHype priority, Spotrac fallback, hand-augmentation, zero-fill default); the resulting `dead_money_panel.csv` is committed at fire time. Documenting the acquisition path's mid-run pivots (if any) is required in `RESULTS_PATH_C.md`.
3. **Unexpected/expected classification frozen before CCF compute.** The classification CSV is committed at the start of the fire, before any panel CCF runs. No reclassification after seeing CCF results.
4. **FE specification locked.** Two-way fixed effects with 5 dead-money lag terms, cluster on team. No specification searches.
5. **Walk-back rescue forbidden.** If disposition 4 (phase offset is just rebuild-cycle phase) or 5 (signal doesn't survive panel) fires, the response is to honestly report the walk-back, not to add controls or reframe.
6. **Single-batch fire.** Methodological flaws → new pre-reg (Path C v1.1), not re-fire.
7. **Path B results stand at their fire commit `aea273d`.** Path C is an extension test, not a re-run of Path B. Both papers' results are published.
8. **Selection bias acknowledgment.** The HoopsHype top-15 dead-money source over-represents teams with public-attention dead money and under-represents teams with quiet expirations. The zero-fill default is documented as a known measurement constraint that the team-FE absorbs (assuming the under-reporting is team-level constant), but the conclusion is qualified accordingly.

## 6. Output artifacts (locked)

All under `D:/NBA_Cap_Phase/`:
- `data/dead_money_panel.csv` — committed at fire time
- `data/event_unexpected_expected_classification.csv` — committed at fire start (before CCF compute)
- `data/path_c_ccf_per_team.csv` — per-team CCF at each lag
- `data/path_c_ccf_aggregate.csv` — median CCF + bootstrap CI
- `data/path_c_fe_regression.csv` — coefficient table from two-way FE specification
- `data/path_c_unexp_exp_split.csv` — CCF + FE on the two subsamples
- `data/path_c_path_b_replication.csv` — regime indicator under FE re-fit
- `figures/path_c_ccf_panel.png` — mean CCF curve across teams + per-team line overlay
- `figures/path_c_fe_coefs.png` — FE coefficient plot with CI
- `figures/path_c_unexp_exp_overlay.png` — subsample CCF overlay
- `RESULTS_PATH_C.md` — umbrella report with disposition cascade

## 7. Timing and commitment

- **Lock event:** git commit of this file to `D:/NBA_Cap_Phase/` repo. Commit SHA recorded in `SHA_LOCK.txt`.
- **Single-batch fire:** after lock, execute (in order):
  1. Data acquisition: HoopsHype dead-money scrape (priority) + Spotrac fallback + hand-augmentation. Commit `data/dead_money_panel.csv`.
  2. Build `data/event_unexpected_expected_classification.csv` from the dead-money panel + Path A+B event list. Commit BEFORE step 3.
  3. Panel CCF + bootstrap CI on per-team peak lag.
  4. Two-way FE regression with 5 dead-money lag terms.
  5. Unexpected-vs-expected split CCF + FE.
  6. Path B regime-indicator FE re-fit.
  7. Disposition selection per §4.
  8. Write `RESULTS_PATH_C.md` + figures.
  9. Commit + push.
- **No re-runs after fire.**

## 8. Sign-off

- **Filed by:** Claude Code (claude-opus-4-7[1m])
- **Sign-off requested from:** mr.nathanhumphrey@gmail.com
- **Repo:** https://github.com/mrnathanhumphrey-droid/nba-cap-phase-offset
- **Lock event:** rename this file (already at `_LOCKED.md` suffix); git add + commit; record SHA in `SHA_LOCK.txt` under a `## Path C v1.0` section.

---

**End of draft v1.0.**
