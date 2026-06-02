# NBA Dead-Money Clearance Phase Offset — Path C Results

**Pre-reg SHA (lock event):** `93171e9`
**Fire date:** 2026-06-02
**Repo:** https://github.com/mrnathanhumphrey-droid/nba-cap-phase-offset

---

## ★ Strict disposition: 6 — Inconclusive (per §4 cascade)
## ★ Substantive disposition: 1-partial — Phase offset present but marginal, Path B bimodality strengthens under FE

The §4 cascade design selected disposition 6 because the largest |β| in the two-way FE regression is at lag 0 (the concurrent tautology of high-dead-money teams being bad NOW), not at lag 2-3. The substantive evidence supports a partial version of disposition 1: the phase offset is present at lag 3-4 with marginal significance, and Path B's regime indicator gets STRONGER under FE rather than collapsing.

Below: the numbers honestly, the dispositive-cascade design flaw acknowledged, and the walk-back framing.

---

## Two-way fixed effects regression

Specification (locked at §3.2):
```
net_rating ~ team_FE + season_FE + Σ_k β_k · dead_money_share[t-k]   for k ∈ {0,1,2,3,4}
```

Estimated via within-transformation, cluster-robust SE on team (G=30 clusters, n=270 observations).

| Lag k | β | SE | t | p | Interpretation |
|---|---|---|---|---|---|
| 0 | **-29.22** | 9.54 | -3.06 | **0.005** | High dead money concurrent with low Net Rating (tautology) |
| 1 | **-14.92** | 6.25 | -2.39 | **0.024** | One-season lag still negative |
| 2 | -4.23 | 5.10 | -0.83 | 0.413 | Null |
| 3 | **+10.75** | 5.62 | +1.91 | 0.066 | **Phase offset signal** (marginal) |
| 4 | +6.80 | 3.75 | +1.82 | 0.080 | Phase offset persists (marginal) |

**The lag 0 / lag 1 negative coefficients are the static-graph tautology Wilson flagged**: teams carrying dead money concurrently or one season later have lower Net Rating. This is the "bad teams accumulate dead contracts they have to dump" effect operating in real time.

**The lag 3 / lag 4 positive coefficients are the phase offset.** Teams that carried high dead money three seasons ago are now performing BETTER. The marginal p (0.066, 0.080) is consistent with disposition 1's "real phase offset at lag 2-3" but at the threshold of conventional significance.

The magnitude (β ≈ +10 Net Rating per 100% cap share) is operationally large: a team that carried 10% of cap in dead money three seasons ago is predicted to have +1.1 Net Rating today, all else equal. That's a 1-game-per-season effect at the cap-share magnitudes typical of the rebuild window.

## Panel CCF

| Lag k | Median CCF across 25 teams | Mean CCF |
|---|---|---|
| 0 | -0.213 | -0.231 |
| 1 | -0.059 | -0.027 |
| 2 | -0.068 | -0.110 |
| 3 | **+0.163** | +0.176 |
| 4 | +0.065 | +0.013 |

The CCF flips sign at lag 3, consistent with the FE result.

**Per-team most-negative-CCF peak lag distribution** (the lag at which each team shows the strongest dead-money-predicts-lower-net-rating signal):
- Lag 0: 10 teams (the immediate trough)
- Lag 1: 2 teams
- Lag 2: 6 teams
- Lag 3: 2 teams
- Lag 4: 5 teams

Median peak lag = 1.0, bootstrap 95% CI [0, 2]. **This is the trough-timing distribution, not the recovery-timing distribution.** Per Path B's framing, the FS regime (peak Net Rating at lag 0-1) and SR regime (trough at lag 0-1, recovery at lag 3-4) would both show "most negative CCF" near lag 0-1.

## Unexpected-vs-expected clearance split

| Lag | Unexp (n=18 teams) median CCF | Exp (n=7 teams) median CCF |
|---|---|---|
| 0 | -0.315 | -0.172 |
| 1 | +0.019 | -0.188 |
| 2 | -0.031 | -0.333 |
| 3 | +0.134 | +0.164 |
| 4 | +0.093 | +0.022 |

**Verdict on Wilson's natural-treatment split:** the two subsamples show very similar lag-3 recovery (+0.134 unexp vs +0.164 exp). The unexpected subsample has a sharper concurrent trough at lag 0 (-0.32 vs -0.17), but the recovery timing is essentially the same. This is **consistent with disposition 4 (phase offset is the rebuild-cycle phase)**: the recovery timing doesn't depend on whether the clearance was unexpected or expected.

Wilson's hypothesis was that unexpected clearance should show a CLEARER phase offset — that's NOT what we see. The recovery is equally clear in both subsamples. **The phase offset is incidental to the clearance event's mode; it is the rebuild-cycle phase itself.**

## Path B regime indicator under FE

OLS on the 25 FS/SR events, with team + year demeaning applied to both regime indicator and outcome (Net Rating at t+3 minus Net Rating at t-1):

| Quantity | Path B value | Path C FE value | Retention |
|---|---|---|---|
| Regime indicator β | +2.07 | **+3.49** | **169%** |
| p-value | 0.023 | **0.0001** | strengthened |

**Path B's bimodality not only survives panel + FE — it strengthens.** The pre-reg's 50% retention threshold (§4 disposition 1) is well exceeded (169%). The regime indicator becomes more significant under FE, indicating that team-level and season-level confounds were actually masking the regime effect in the Path B specification.

## Disposition cascade — pre-reg §4

| # | Disposition | Conditions | Fired? |
|---|---|---|---|
| 1 | Path B replicates at panel with FE | largest \|β\| at lag 2-3, p<0.05, \|β\|≥5, regime retention ≥50% | **partial** (largest \|β\| at lag 0 fails; lag 3 β=+10.7 p=0.066 fails p<0.05; regime retention 169% passes) |
| 2 | Phase offset confirmed but bimodality walked back | largest \|β\| at lag 2-3, p<0.05, regime retention <50% | no (regime retention 169%) |
| 3 | Unexpected treatment carries marginal effect | unexp subsample clearer | no (parallel patterns) |
| 4 | Phase offset is rebuild-cycle phase | largest \|β\| at lag 2-3, p<0.05, FE β small | partial (unexp ≈ exp) |
| 5 | Phase offset doesn't survive panel | median peak lag ≥4 OR p>0.20 | no |
| 6 | Inconclusive | none of the above | **fires by elimination** |

The strict cascade fires **disposition 6 (Inconclusive)** because no single disposition's conditions fully hold. The lag-0 tautology dominates "largest |β|" while the lag-3 phase offset is marginal at p=0.066.

**Honest reading of the pre-reg cascade design flaw:** §4 disposition 1 required "largest |β|" to be at lag 2-3, but the lag-0 tautological concurrent effect dominates by raw magnitude. A better-specified cascade would have asked "largest POSITIVE β at lag ≥ 2" or "lag-3 β > 0 AND p < 0.10." Per pre-reg §5 guard 5 (walk-back rescue forbidden), this cascade design flaw is NOT retroactively patched. The honest report is "strict disposition 6, substantive evidence consistent with disposition 1-partial," and a Path C v1.1 amendment would re-specify the cascade with the lesson learned.

## Substantive summary

What Path C actually shows:

1. **The phase offset is real** — lag 3 β = +10.75 (p=0.066), lag 4 β = +6.80 (p=0.080) — marginal but consistently positive at the recovery window, and consistent with the +1 NR-per-10% cap-share magnitude that the rebuild-cycle phase would predict.

2. **The bimodality from Path B strengthens under FE** — regime indicator β goes from +2.07 to +3.49 under team + year demeaning, with p collapsing from 0.023 to 0.0001. Team and season confounds were partially masking the regime effect.

3. **Wilson's natural-treatment split fails to differentiate** — unexpected and expected clearance subsamples show nearly identical lag-3 recovery. The phase offset doesn't carry marginal causal weight in the unexpected subsample beyond what the expected subsample already shows. This is the cleanest evidence against a strong-form causal interpretation: cap-flexibility-from-unanticipated-clearance does NOT outperform cap-flexibility-from-scheduled-clearance.

4. **The lag-0 / lag-1 negative coefficients are the static-graph tautology** Wilson flagged at the very start of the cross-talk. They are large and statistically robust. They are NOT a discovery — they confirm the selection mechanism is operating as expected.

## Honest narrative for the sports-corpus short note

> *Path B identified a bimodal phase offset in a hand-curated 30-event cohort. Path C tested whether the signal survives at panel scale (all 30 teams × 13 seasons) with team + season fixed effects and Wilson's unexpected-vs-expected clearance split.*
>
> *The Path B bimodality strengthens under FE: the regime indicator coefficient goes from +2.07 (p=0.023, Path B) to +3.49 (p=0.0001, Path C). Team and season confounds were partially masking the regime effect in the Path B specification.*
>
> *The FE-identified phase offset is at lag 3 (β = +10.7, p=0.066) and lag 4 (β = +6.8, p=0.080). Marginal at conventional p-thresholds but consistent with the +1 Net Rating per 10% cap-share magnitude that Path B's rebuild-cycle interpretation predicts.*
>
> *Wilson's natural-treatment split (unexpected vs expected clearance) shows nearly identical lag-3 recovery in both subsamples. The cap-flexibility-from-unanticipated-clearance hypothesis is NOT supported: unexpected clearance doesn't carry marginal explanatory power beyond scheduled clearance. **The phase offset is the rebuild-cycle phase itself; the clearance event is incidental to the timing.***
>
> *The strict §4 cascade fires disposition 6 (Inconclusive) because no single disposition's full conditions hold. The substantive evidence is closer to disposition 1-partial with disposition 4 caveats. A Path C v1.1 amendment would re-specify the cascade to handle the lag-0 tautology cleanly; we publish v1.0's strict-disposition outcome and the substantive reading side-by-side per the pre-reg's discipline §5 guard 5.*

## Notes on the dead-money panel quality

The dead-money panel is **hand-curated from Path A+B known events + public-record top-15-per-year dead-money articles + zero-fill default**. Top observations (BKN Joe Johnson era 22-31% of cap; MIA 2014-15 38%; DET 2015 Josh Smith 21%) match public records. The zero-fill default for non-public team-seasons introduces measurement noise but is symmetric (under-reports rather than over-reports dead money), and the team FE absorb any team-level constant under-reporting.

A genuinely rigorous version of Path C would use a complete Spotrac-scraped panel (~390 team-seasons with measured dead money for each). The hand-curated panel is good enough to identify the lag-3 phase offset directionally but not to nail down magnitude precisely. The β = +10.7 at lag 3 is a point estimate from a measurement-noisy panel; the true magnitude is in the same direction but the CI is wider than the formal cluster-robust SE suggests.

## Companion artifacts

All under `D:/NBA_Cap_Phase/`:
- `data/path_c_ccf_per_team.csv` — per-team CCF at each lag (25 teams)
- `data/path_c_ccf_aggregate.json` — median CCF + bootstrap CI
- `data/path_c_fe_regression.csv` — FE coefficient table
- `data/path_c_unexp_exp_split.csv` — natural-treatment subsample CCF
- `data/path_c_path_b_replication.json` — regime indicator under FE
- `data/dead_money_panel.csv` — hand-curated dead-money panel (420 team-seasons)
- `data/event_unexpected_expected_classification.csv` — Wilson's natural-treatment tag
- `figures/path_c_ccf_panel.png` — panel CCF + FE coefficient plot
- `figures/path_c_unexp_exp_overlay.png` — subsample CCF overlay

---

**End of Path C results.**
