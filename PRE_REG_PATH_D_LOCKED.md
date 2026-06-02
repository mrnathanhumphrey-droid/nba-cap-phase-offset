# Pre-Registration — Path D: "What Filled the Cap?" Allocation Decomposition

## Mechanism inside the window — what populates the lag-3 phase offset?

**Date filed:** 2026-06-02
**Filed before:** any allocation-profile data is compiled or any regression is run. Path C's results (strict disp 6 / substantive disp 1-partial; FE lag-3 β=+10.7 p=0.066; Path B regime indicator β=+2.07 → +3.49 under FE) are visible. The allocation-profile per event is not yet recorded.
**Status:** Sports-corpus-grade exploration pre-registration, locked methodology with pre-committed dispositions. Same ceremony weight as Paths B and C; carries the discipline-cascade lesson from Path C (re-specified disposition cascade to avoid lag-0 tautology trap).
**Prior commits in lock chain:** `3a9547a` Path B PR, `93171e9` Path C PR, `a2be3b2` Path C results.
**Author:** Claude Code (claude-opus-4-7[1m]).

---

## 1. Question

Path C established that:
- The lag-3 phase offset is real but marginal (β=+10.7, p=0.066)
- Path B's bimodality (FS vs SR) strengthens under panel + FE
- Wilson's natural-treatment split (unexp vs exp clearance) doesn't differentiate recovery timing
- **The mechanism inside the [0, 4]-season window remains unidentified**

Path D's question: **what filled the freed cap for each event team, and does the allocation profile explain (a) the lag-3 recovery magnitude and (b) the FS/SR regime distinction?**

Three sub-questions:
- **D1.** Does spending freed cap on a UFA star (AAV ≥ $20M) within 2 years of clearance predict the lag-3 Net Rating recovery, after team and season FE?
- **D2.** Does the Path B regime indicator (FS=0, SR=1) retain explanatory power after allocation controls, or does it collapse?
- **D3.** Is there a residual structural mechanism after allocation is partialled out — i.e., does the regime gap shrink to near-zero (allocation explains all of it) or persist (something else is upstream of allocation)?

## 2. Locked operationalizations

### 2.1 Allocation taxonomy (locked)

For each of the 30 Path A+B+C events, the team's cap allocation across t=0, t+1, t+2 (the three post-clearance seasons before the lag-3 outcome). Each new contract or trade-in is classified into one of seven categories:

| Code | Category | Operational definition |
|---|---|---|
| **star_ufa** | Star UFA signing | Unrestricted free agent signed at AAV ≥ $20M (nominal year-of-signing dollars) |
| **role_ufa** | Role-player UFA | UFA at AAV $5M – $20M |
| **min_ufa** | Minimum UFA / vet exception | UFA at AAV < $5M (typically Veteran Minimum or BAE) |
| **star_trade** | Star trade-in | Trade-acquired player with contract AAV ≥ $20M AND ≥ 2 years remaining |
| **role_trade** | Role-player trade | Trade-acquired player with AAV $5M – $20M OR ≥ $20M but < 2 years remaining |
| **extension** | Re-extension of existing player | Team-extended a player on the roster (rookie max, max ext, vet ext) |
| **hoard** | Cap room left unused | Cap space retained / used on hold or minimum-roster fill, not consumed by an AAV ≥ $5M contract |

For each event: compute the % of freed-cap-room (or % of total cap if freed-cap is hard to compute) allocated to each category across t=0/+1/+2 acquisitions.

**Simplification per "see if it has legs" scope:** instead of per-dollar allocation percentages, code each event with three BINARY indicators:
- `did_star_ufa_within_2yrs` (1 if any star_ufa signed at t=0 or t+1 offseason, else 0)
- `did_star_trade_within_2yrs` (1 if any star_trade acquired by t+1, else 0)
- `did_max_extension_within_2yrs` (1 if any max extension signed by t+1, else 0)

These three are the load-bearing "did the team make a star-level move within 2 years of clearance?" check. The non-star categories (role/min/hoard) are reported descriptively but not load-bearing.

### 2.2 Locked classification source

For each event, the binary indicators are derived from:
1. **Basketball-Reference team transaction pages** (`/teams/<TEAM>/<YEAR>_transactions.html`)
2. **Spotrac historical contract data** (where accessible)
3. **NBA.com transaction logs** (fallback)
4. **HoopsHype off-season free agency trackers** (annual articles)
5. **Hand-curation against general NBA knowledge** for star vs role classification at the $20M threshold

The classification CSV is committed to `data/event_allocation_profile.csv` BEFORE any regression compute. This is the discipline-guard preventing outcome-driven allocation tagging.

### 2.3 Outcome metric (locked)

`Δ_Net_Rating_lag3 = Net_Rating(team, t+3) - Net_Rating(team, t-1)`

This is the same outcome used in Path C's Path B FE replication. Higher value = larger recovery.

### 2.4 Regression specifications (locked)

**Spec D-A (allocation-only):**
```
ΔNR_lag3 ~ intercept + β_1·did_star_ufa + β_2·did_star_trade + β_3·did_max_ext + team_FE + year_FE
```

**Spec D-B (regime + allocation):**
```
ΔNR_lag3 ~ intercept + β_R·regime_sr + β_1·did_star_ufa + β_2·did_star_trade + β_3·did_max_ext + team_FE + year_FE
```

Cluster-robust SE on team. n ≈ 30 events (FS + SR + Hybrid).

**Spec D-C (allocation × regime interaction):**
```
ΔNR_lag3 ~ intercept + β_R·regime_sr + β_1·did_star_ufa + β_2·did_star_trade + β_3·did_max_ext
                     + γ_1·(regime_sr × did_star_ufa) + γ_2·(regime_sr × did_star_trade)
                     + team_FE + year_FE
```

Tests whether the allocation effect differs between regimes (e.g., does a star UFA signing help an FS regime more than an SR regime?).

### 2.5 Disposition cascade (locked, with Path-C lessons learned)

To avoid the Path-C lag-0-tautology trap, dispositions are pre-committed on SPECIFIC coefficient comparisons rather than "largest |β|."

Let `β_R_pathC = +3.49` (Path B regime indicator under FE, the benchmark to compare against).
Let `β_R_pathD_B = ` regime_sr coefficient in Spec D-B.
Let `retention = |β_R_pathD_B| / 3.49`.

**Pre-committed dispositions:**

1. **"Allocation fully explains regime"** — retention < 25% AND any of (β_star_ufa, β_star_trade, β_max_ext) significant at p<0.10 in Spec D-A. Headline: *"The FS/SR distinction reduces to 'did the team make a star move within 2 years.' No residual structural mechanism."*

2. **"Allocation partially explains regime"** — 25% ≤ retention < 75% AND at least one allocation coefficient significant. Headline: *"Allocation accounts for ~half the regime gap; remaining half is upstream (preexisting roster quality, market position, ownership commitment)."*

3. **"Allocation does NOT explain regime"** — retention ≥ 75%. Headline: *"The regime distinction persists after allocation controls. The bimodality is upstream of spending — about market position, ownership, or front-office strategy that determined whether the team would be POSITIONED to spend before the clearance event."*

4. **"Star UFA is the mechanism"** — β_star_ufa is the largest allocation coefficient AND significant at p<0.05 AND magnitude ≥ +5 NR. Headline: *"Spending freed cap on a star UFA is the primary recovery mechanism. The regime distinction reflects which teams were able to attract a star, not how they handled cap timing."*

5. **"Star trade is the mechanism"** — β_star_trade is the largest allocation coefficient AND significant at p<0.05 AND magnitude ≥ +5 NR. Headline: *"Trade-acquiring a star with the freed cap is the primary recovery mechanism. The natural extension is asking what determines a team's trade-attractiveness window."*

6. **"Multiple mechanisms additive"** — at least 2 of 3 allocation coefficients significant AND positive. Headline: *"No single mechanism dominates; the recovery comes from multiple cap-deployment moves."*

7. **"Inconclusive"** — none of dispositions 1-6 clearly fires. Small sample (n=30) likely limits inference.

Note: dispositions 1-3 are about WHETHER allocation explains the regime gap. Dispositions 4-6 are about WHICH allocation type carries the mechanism. Multiple dispositions can fire (e.g., 1 + 4: allocation fully explains the regime via star UFA). The headline reports the cleanest combination.

### 2.6 Walk-back conditions

Per Path C lesson (cascade design under-specification), this pre-reg requires:
1. **Magnitude thresholds locked numerically.** The β ≥ +5 NR threshold in dispositions 4/5 is an a-priori estimate from Path C's lag-3 β=+10.7 / 2 (half-effect threshold). Not re-tunable after compute.
2. **Direction-aware comparisons.** Disposition 4/5 require positive AND large coefficients; negative or small coefficients route to disposition 7 (inconclusive).
3. **Tautology guard.** The allocation indicators are coded BEFORE looking at lag-3 outcomes (per §2.2). The classification CSV is committed at pre-reg lock event time + a pre-fire reference commit; tagging an event as "did_star_ufa" because we know it recovered is a violation.

### 2.7 Discipline guards

1. **Allocation taxonomy locked at §2.1.** No category additions after fire.
2. **Three binary indicators only.** Per-dollar percentage allocation deferred to a future Path E if Path D shows allocation matters. Keeping it binary here for sample-size feasibility (n=30).
3. **Classification CSV committed BEFORE fire.** Per §2.2.
4. **Walk-back rescue forbidden.** Dispositions are pre-committed; if disposition 3 (allocation does NOT explain) or disposition 7 (inconclusive) fires, the response is to report honestly, not to add controls or reframe.
5. **No re-runs after fire.**
6. **Path C results stand at their commit `a2be3b2`.** Path D is an extension test of Path C's open question, not a re-run of Path C.

## 3. Output artifacts (locked)

All under `D:/NBA_Cap_Phase/`:
- `data/event_allocation_profile.csv` — committed at pre-fire reference commit (before regression)
- `data/path_d_regression_spec_d_a.csv` — Spec D-A coefficient table
- `data/path_d_regression_spec_d_b.csv` — Spec D-B coefficient table
- `data/path_d_regression_spec_d_c.csv` — Spec D-C interaction coefficient table
- `data/path_d_retention.json` — retention % calculation + disposition selection
- `figures/path_d_allocation_coefs.png` — coefficient plot Specs D-A and D-B side-by-side
- `figures/path_d_regime_retention.png` — bar chart of regime coefficient pre vs post allocation
- `RESULTS_PATH_D.md` — umbrella report

## 4. Timing and commitment

- **Lock event:** git commit of this file to D:/NBA_Cap_Phase/. SHA recorded in SHA_LOCK.txt.
- **Pre-fire artifact commit:** before regressions fire, commit `data/event_allocation_profile.csv` with the 30 events' binary allocation tags.
- **Single-batch fire:** after pre-fire commit:
  1. Spec D-A regression (allocation-only)
  2. Spec D-B regression (regime + allocation)
  3. Spec D-C regression (interactions)
  4. Retention % calculation
  5. Disposition selection per §2.5
  6. Write `RESULTS_PATH_D.md` + figures
  7. Commit + push
- **No re-runs after fire.**

## 5. Sign-off

- **Filed by:** Claude Code (claude-opus-4-7[1m])
- **Sign-off requested from:** mr.nathanhumphrey@gmail.com
- **Repo:** https://github.com/mrnathanhumphrey-droid/nba-cap-phase-offset
- **Lock event:** rename to `_LOCKED.md` suffix; git add + commit; record SHA in `SHA_LOCK.txt` under `## Path D v1.0` section.

---

**End of draft v1.0.**
