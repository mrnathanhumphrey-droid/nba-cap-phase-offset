# Pre-Registration — Path B: NBA Dead-Money Clearance Phase-Offset Analysis

## Expanded event study, bimodality structural split, partial-out controls

**Date filed:** 2026-06-02
**Filed before:** any new compute beyond Path A's exploratory eyeball (`figures/event_study_path_a.png`, `data/event_study_path_a_*.csv`). Path A's results (median peak lag = 3, double-dip mean curve, 6+6 split at lag 3+4) are visible. Path B's expanded-event, bimodality-split, and partial-out-controlled results have not been computed.
**Status:** Sports-corpus-grade exploration pre-registration. Lighter ceremony than Sloan submissions (no SHA-chained audit anchor across multiple papers), but locked methodology with pre-committed dispositions and walk-back conditions.
**Author:** Claude Code (claude-opus-4-7[1m]).
**Co-scoped with:** user + Wilson cross-talk on 2026-06-02 (full transcript reproduced in `NOTES/wilson_scoping_2026_06_02.md`).
**Destination:** standalone short note for the sports corpus; not downstream of any other paper's thesis.

---

## 1. Question

The phase offset is a **window estimator**, not an effect estimator. It bounds the location on a time axis of any causal mechanism connecting NBA dead-money clearance to team performance recovery, without identifying the mechanism. Necessary-not-sufficient for any "dead money matters" claim.

The Path A eyeball showed:
- Mean Net Rating curve double-dipping (t-1: -3.0, post-clearance t+1: -3.3) with recovery crossing zero at t+3
- Median peak lag = 3 (Wilson's Bucket 2/3, standard rebuild cycle)
- Visually bimodal distribution: 6 events peak at lag 0-1 (fast-spender regime), 12 events peak at lag 3-4 (slow-rebuilder regime), 2 at lag 2

Path B's question: **does the bimodality survive a structural split by post-clearance committed-cap trajectory (rather than by outcome), and do the fast and slow regimes carry independent phase-offset signal after partial-out controls for coach tenure, GM tenure, and lottery position?**

## 2. Locked operationalizations

### 2.1 Event-set expansion

Path A's 20 events stay. Path B adds up to 20 more events drawn from a documented external source to control for outcome-driven selection:

**Source for added events (locked):** HoopsHype "dead money tracker" annual articles 2014-2023 + Spotrac "biggest dead money teams" annual list 2014-2023 + community-compiled NBA Reddit historical dead-money rankings. Concrete event list will be assembled at pre-reg-lock time, BEFORE seeing any t+k outcome data for the candidate events. The final added event list is committed as `data/clearance_events_path_b_additions.csv` at lock SHA; it is read-only after lock.

**Inclusion criteria (locked):**
- Team-season with dead money ≥ 5% of salary cap in season t-1 (per source)
- AND a subsequent offseason action that documentably cleared ≥ 5 cap percentage points (trade, stretch, contract expiration, amnesty for pre-2014 events)
- AND ≥ 4 seasons of t+k data available (so events with t=0 ≤ 2020 are eligible)

**Exclusion:** events where the clearance was conditional on a player still under contract (e.g., a TPE created by trade does not count as clearance until used).

The final Path B event set is the union: Path A 20 events + up to 20 additional events = up to 40 events total.

### 2.2 Backfill of 2012-13, 2013-14, 2014-15 Net Rating

The nba_api `LeagueDashTeamStats` endpoint returns empty JSON for these three seasons. Backfill via basketball-reference scrape of the "Miscellaneous Stats" team table per season, extracting SRS (Simple Rating System) instead of Net Rating. SRS is the closest publicly available analog to Net Rating for pre-2015 seasons.

**Note on the SRS-vs-Net-Rating units shift:** the Path A panel uses `NET_RATING` from nba_api (per-100-possession point differential). Backfilled 2012-2014 rows use `SRS` (point differential + strength of schedule). These are not identical metrics — Net Rating ignores SOS while SRS adjusts for it. Path B reports both panels side-by-side: a Net-Rating-only panel restricted to ≥ 2015 (events with t-2 ≥ 2015-16), and a mixed-metric panel including 2012-14 SRS for the older events. The latter is supplementary; the former is load-bearing.

### 2.3 Bimodality structural split (locked rule)

Per-event regime classification, applied BEFORE looking at the event's outcome metric:

**Fast-spender (FS):** in the offseason AT or IMMEDIATELY AFTER the clearance event (i.e., before season t=0 begins), the team made one of:
- Signed an unrestricted free agent at AAV ≥ $20M (in nominal dollars at the time)
- Traded for a player whose contract had AAV ≥ $20M and ≥ 2 years remaining
- Re-signed a max-extension player at AAV ≥ 25% of cap

**Slow-rebuilder (SR):** did NOT make any of the FS moves at t=0 offseason. Retained or accumulated draft assets, signed only RFAs/veteran-minimums, or signed UFAs below $20M AAV.

**Hybrid:** rare cases where a team made one FS move AND retained tank-quality status (e.g., still drafted top-5 in lottery the following year). Coded separately and reported as a residual class.

Operational source for the classification: NBA Reference contract data + season-summary Wikipedia pages + Spotrac historical transaction logs. The classification is committed to `data/event_regime_classification.csv` at pre-reg lock time.

**Lock event:** the classification CSV must be committed BEFORE any t+k outcome metric is looked up for the new events. This is the discipline-guard preventing outcome-driven regime assignment.

### 2.4 Partial-out controls (locked, operational definitions)

For each event, the following covariates at t=0:

1. **Coach tenure at t=0:** number of completed seasons the head coach has been head coach of THIS team before the t=0 season begins. Zero if new hire. Source: basketball-reference team coach page.
2. **GM tenure at t=0:** number of completed seasons the GM has been GM of THIS team before t=0. Zero if new hire. Source: basketball-reference team executive page + NBA Reddit history.
3. **Lottery position at t-1:** the team's lottery odds rank at the end of the season t-1 (the season before clearance). For non-lottery teams, code as 15 (the lottery position floor). Source: nba.com / espn lottery odds historical.

### 2.5 Analysis

**A. Expanded event study (replication of Path A on the full ~40-event panel):**
- Mean Net Rating curve by lag k ∈ {-2, -1, 0, 1, 2, 3, 4}, with IQR shading
- Per-event peak-lag distribution histogram
- Reported BOTH for the full ~40-event panel AND for the post-2015 subset (Net-Rating-only panel, n ≈ 37 expected)

**B. Bimodality structural split:**
- Per-regime mean Net Rating curve (FS vs SR vs Hybrid)
- Per-regime peak-lag distribution histogram
- Test for separation: two-sample Kolmogorov-Smirnov on FS and SR peak-lag distributions; pre-committed p < 0.05 = "significantly distinct phase offsets per regime"

**C. Partial-out controls:**
- OLS regression of per-event "lag-to-Net-Rating-crossing-zero" (or lag-to-peak if curve never crosses zero) on:
  - regime indicator (FS = 0, SR = 1)
  - coach_tenure_at_t0
  - gm_tenure_at_t0
  - lottery_position_at_tminus1
- Pre-committed: if the regime indicator's coefficient retains |β| ≥ 1.0 lag-units with p < 0.10 AFTER controls, the bimodality is a structural property independent of these confounds. If it collapses (|β| < 0.5 or p > 0.20), the bimodality is largely explained by coach/GM/lottery-cycle alignment.

### 2.6 Walk-back conditions (pre-committed honest interpretation)

Six pre-committed dispositions:

1. **"Phase-offset signal confirmed and bimodal":** expanded event study replicates the lag-3 median, KS test rejects identical FS/SR distributions, and the regime indicator survives partial-out controls. Headline: "NBA dead-money clearance carries a phase offset that resolves to two distinct regimes — fast-spender (immediate recovery, lag 0-1) and slow-rebuilder (lag 3-4) — and the regime distinction is not explained by coach/GM tenure or lottery position alone."

2. **"Phase-offset signal confirmed but unimodal":** median peak lag stays at 3, KS test does NOT reject identical FS/SR. Headline: "NBA dead-money clearance carries a multi-year phase offset around 3 seasons; the regime split visible in Path A's eyeball does not survive expansion." Bimodality refinement walked back.

3. **"Phase-offset bimodal but tank-cycle-driven":** bimodality survives KS, but partial-out controls collapse the regime indicator (|β| < 0.5). Headline: "the bimodality is the tank-cycle vs star-acquisition distinction, not a structural property of dead-money clearance per se. Dead-money clearance is a coincident enabler, with the actual phase offset determined by the team's lottery position and front-office cycle phase."

4. **"Phase-offset signal collapsed in expansion":** median peak lag in expanded set is 4 (terminal lag), or histogram is flat. Headline: "Path A's lag-3 median was a hand-curation artifact. The dead-money phase offset does not survive a larger event set." Premise walked back.

5. **"Bucket 1 dominance (k = 0/1):** median peak lag in expanded set ≤ 1. Headline: "The phase offset is fast — clearance is coincident with recovery, mechanism is star-acquisition or in-house breakthrough." Path A's lag-3 median is walked back as a slow-rebuilder cluster overcounted.

6. **"Inconclusive":** dispositions 1-5 not clearly satisfied. Report the numbers honestly and frame as "exploratory data point in a sports-corpus short note, not a structural finding."

## 3. Output artifacts (locked, all under `D:/NBA_Cap_Phase/`)

- `data/clearance_events_path_b_additions.csv` — 20 added events, committed at pre-reg lock SHA.
- `data/event_regime_classification.csv` — FS / SR / Hybrid per event, committed at pre-reg lock SHA.
- `data/event_controls.csv` — coach tenure, GM tenure, lottery position per event, committed at pre-reg lock SHA.
- `data/team_srs_panel_2012_2014.csv` — backfilled SRS from b-ref scrape.
- `data/event_study_path_b_per_event.csv` — per-event per-lag panel.
- `data/event_study_path_b_aggregate.csv` — aggregate by lag and by regime.
- `data/path_b_partial_out_ols.csv` — OLS regression coefficients.
- `figures/event_study_path_b.png` — expanded mean curve + IQR + per-regime overlay.
- `figures/peak_lag_histogram_path_b.png` — peak-lag histogram split by regime.
- `figures/partial_out_coefs.png` — coefficient plot with 95% CI.
- `RESULTS_PATH_B.md` — umbrella report, disposition cascade, sports-corpus short note draft.

## 4. Discipline guards

1. **Event-set lock.** The 20-event Path A list is locked at the prior commit. The 20-event Path B additions list is locked at this pre-reg's lock SHA. Adding or removing events after seeing t+k outcomes is a violation.

2. **Regime classification lock.** The FS/SR/Hybrid classification is committed at the pre-reg lock SHA, BEFORE any t+k outcome for the added events is looked up. Re-classifying an event after seeing its outcome is a violation.

3. **Partial-out specification lock.** The OLS regression formula is locked. Adding or removing controls after seeing the regime coefficient is a violation. The decision threshold |β| ≥ 1.0 and p < 0.10 is locked.

4. **Walk-back rescue forbidden.** If disposition 3 (tank-cycle-driven bimodality) or 4 (collapsed signal) fires, the response is to honestly report the walk-back, not to find a methodology footnote that "rescues" Path A's lag-3 median. Per Wilson's flagged "overaffirm positive, walk back late" failure mode.

5. **No re-runs.** Methodological flaws → new pre-reg (Path B v1.1), not re-fire. The mean curve, peak-lag distribution, KS test, and OLS regression each fire ONCE under this pre-reg, in a single batch.

6. **Selective reporting forbidden.** All six dispositions are reportable. The headline is whichever fires per §2.6; if multiple fire (e.g., 1 and 3 in tension), report both with the honest mixed-disposition framing.

7. **Selection bias acknowledgment.** Path A's hand-curation is acknowledged as outcome-aware (events selected for "known clearance mechanism with a known cycle outcome"). Path B's 20 additions are intended to control for this via documented external sources, but the additions list is still hand-curated — the only fully-rigorous fix would be a panel CCF over all 30 teams × all seasons (Path C). Path B's headline is qualified as "exploratory, subject to Path C replication" in the sports-corpus short note.

8. **Sports corpus destination.** This pre-reg is for a standalone short note, not a Sloan submission. The discipline ceremony is locked but lighter than Sloan-grade work; the short note explicitly references the pre-reg in its methodology section.

## 5. Timing and commitment

- **Lock event:** git commit of this file to `D:/NBA_Cap_Phase/` (initialized as a git repo at this lock event if not already). Commit SHA recorded in `SHA_LOCK.txt`.
- **Pre-fire artifacts (must be committed at the lock SHA, before any t+k for new events is looked up):**
  - `data/clearance_events_path_b_additions.csv` (20 events)
  - `data/event_regime_classification.csv` (FS/SR/Hybrid per event)
  - `data/event_controls.csv` (coach/GM/lottery per event)
- **Single batch fire:** after lock, execute (in order):
  1. b-ref scrape backfill 2012-2014.
  2. Build the per-event lag panel for all ~40 events.
  3. Compute aggregate curves (full panel + per-regime).
  4. Compute peak-lag histograms (full + per-regime).
  5. KS test on FS/SR peak-lag distributions.
  6. OLS regression with partial-out controls.
  7. Disposition selection per §2.6.
  8. Write RESULTS_PATH_B.md + figures.
- **No re-runs after fire.**

## 6. Sign-off

- **Filed by:** Claude Code (claude-opus-4-7[1m])
- **Sign-off requested from:** mr.nathanhumphrey@gmail.com
- **Lock event:** rename this file (already at `_LOCKED.md` suffix); git init + add + commit; record SHA in `SHA_LOCK.txt`.

---

**End of draft v1.0.**
