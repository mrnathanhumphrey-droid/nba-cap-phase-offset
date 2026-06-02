# NBA Dead-Money Clearance Phase Offset — Path D Results

**Pre-reg SHA (lock event):** `3a5af3c`
**Allocation pre-fire reference:** `33f46d8`
**Fire date:** 2026-06-02
**Repo:** https://github.com/mrnathanhumphrey-droid/nba-cap-phase-offset

---

## ★ Strict disposition: 3 — Allocation does NOT explain regime (retention 498%)
## ★ Substantive disposition: Inconclusive — multicollinearity-induced sign flip + small sample (n=29)

This is a Path-C-style cascade lesson, intensified. The strict cascade selects disposition 3 because the regime indicator's absolute magnitude inflates under allocation controls (|β|: 3.49 → 17.38). But the SIGN FLIPS (+3.49 → -17.38), revealing a multicollinearity-induced suppression effect rather than a clean retention of the regime gap. The honest read: **the sample (n=29) and specification (4 covariates + two-way FE) are pathologically underpowered for what Path D was asking. Allocation behavior and FS/SR regime are nearly collinear by construction**, and partialling them apart in this sample produces uninterpretable coefficients.

The substantive disposition is **inconclusive**: Path D cannot identify the mechanism inside the window in this sample. The hand-curated 30-event panel that gave Path A/B/C their headline doesn't have the variance Path D needed.

---

## What the regression specifications fired

### Spec D-A — allocation only, two-way FE (n=29, clusters=26)

| Term | β | SE (cluster-robust) | t | p |
|---|---|---|---|---|
| did_star_ufa | +0.96 | 4.61 | 0.21 | 0.837 |
| did_star_trade | -4.41 | 4.80 | -0.92 | 0.367 |
| did_max_extension | -3.94 | 2.40 | -1.64 | 0.113 |

**Reading:** None of the three allocation indicators is statistically significant on its own. did_max_extension is marginally negative (counter-intuitive: extending your own max player slightly hurts lag-3 recovery in this sample). did_star_trade is negatively-signed but null. did_star_ufa is null and positively signed.

The pre-reg required β ≥ +5 NR and p < 0.05 for disposition 4 (star_ufa is mechanism) or 5 (star_trade is mechanism). Neither fires. The pre-reg required any allocation coefficient at p < 0.10 to enable dispositions 1-2. Only did_max_extension passes the p < 0.15 weakened threshold and it's NEGATIVELY signed.

### Spec D-B — regime + allocation, two-way FE (n=29)

| Term | β | SE | t | p |
|---|---|---|---|---|
| **regime_sr** | **-17.38** | 3.30 | -5.26 | **0.000** |
| did_star_ufa | -10.90 | 4.16 | -2.62 | 0.015 |
| did_star_trade | -23.97 | 7.93 | -3.02 | 0.006 |
| did_max_extension | -4.38 | 1.13 | -3.88 | 0.001 |

**Reading:** When regime is added to the spec, EVERYTHING flips sign and becomes statistically significant in the wrong direction. The regime indicator goes from +3.49 (Path C) to -17.38 (here) — a 498% magnitude retention WITH SIGN FLIP. This is the textbook signature of multicollinearity-induced suppression.

The pre-reg cascade computes retention as |β_D-B| / β_C_benchmark = 17.38 / 3.49 = 498%, which exceeds the 75% threshold for disposition 3 ("allocation does NOT explain regime"). But the sign flip means we cannot honestly say "the regime persists after allocation controls." It says "the regime coefficient becomes a wholly different artifact of an overspecified regression."

### Spec D-C — interactions (n=29)

| Term | β | SE | t | p |
|---|---|---|---|---|
| regime_sr | -11.96 | 4.57 | -2.62 | 0.015 |
| did_star_ufa | -12.47 | 5.18 | -2.41 | 0.024 |
| did_star_trade | -19.06 | 5.96 | -3.20 | 0.004 |
| did_max_extension | -2.72 | 3.13 | -0.87 | 0.393 |
| int_sr × star_ufa | -0.65 | 39.44 | -0.02 | 0.987 |
| int_sr × star_trade | +50.40 | 41.01 | +1.23 | 0.230 |

**Reading:** Interaction terms have enormous SEs (~40) indicating the n=29 sample cannot estimate them. The non-interaction coefficients continue the sign-flipped pattern from D-B. Spec D-C confirms that the joint specification of regime + allocation + interactions overspecifies the sample.

---

## Why the cascade design issued disposition 3 here

The pre-reg §2.5 cascade computed retention as `|β_regime_d_b| / β_C_benchmark`. The absolute-value rule was a Path-C-lesson-applied attempt to avoid the lag-0-tautology trap. But absolute-value retention misses the sign-flip pathology: a regime indicator going from +3.49 to -17.38 has retention = 498% by the absolute rule, but is substantively MEANINGLESS as a measure of "the regime gap persisting." A sign flip means the partial regression's regime coefficient measures something different from the marginal regression's regime coefficient; they aren't comparable in magnitude.

Per pre-reg §5 guard 5 (walk-back rescue forbidden), the strict-cascade-disposition stands as published. A Path D v1.1 amendment would re-specify the cascade with sign-preservation: "retention = sign(β_d_b) × β_d_b / β_C_benchmark, where retention < 0 is reclassified as multicollinearity-induced sign flip → inconclusive."

---

## Univariate evidence that DOES survive

Setting aside the regression specifications, the simple mean Δ_NR_lag3 by regime tells a coherent story:

| Regime | n | Mean Δ_NR_lag3 | Median |
|---|---|---|---|
| FS | 3 | **-2.40** | -4.00 |
| SR | 22 | **+3.01** | +2.45 |
| Hybrid | 4 | +1.10 | -1.25 |

**FS regime teams DECLINE from t-1 to t+3** (mean -2.4 NR points). **SR regime teams IMPROVE** (mean +3.0). This is consistent with Path B's finding: FS regime peaks at lag 0 then declines toward t+3; SR regime troughs at lag 0 then recovers by t+3. The Δ(t+3 - t-1) outcome captures the rising arc for SR and the descending arc for FS.

By allocation tag (univariate, ignoring regime):

| Indicator | n=0 group mean | n=1 group mean | Δ |
|---|---|---|---|
| did_star_ufa | +1.82 | +3.96 | **+2.14** |
| did_star_trade | +2.74 | **-1.25** | **-3.99** |
| did_max_extension | +2.03 | +2.54 | +0.51 |

**Univariate, star_ufa is positive and star_trade is NEGATIVE.** This is consistent with Path B's FS-trade-acquired-star events (LAL 2019, TOR 2018) showing peak-then-decline (FS regime peaks at clearance year). Star trades are coincident with peaks; lag-3 recovery measured t+3 - t-1 captures the descending arm.

So the univariate analysis says:
- SR teams improve, FS teams decline (over t-1 → t+3)
- Star UFAs (BKN 2018 KD/Kyrie, PHI 2016 Redick, ORL 2018 Vucevic) are associated with moderate improvement
- Star trades (LAL 2019 AD, IND 2017 Oladipo, SAS 2018 DeRozan, GSW 2019 Russell) are associated with DECLINE
- Max extensions are roughly neutral

This is consistent with Path B/C's bimodality interpretation: clearance-coincident-with-star-acquisition (FS regime) is a peak event, not a recovery event. The lag-3 recovery is the SR regime's signature.

---

## What Path D rules out

**Wilson's "what filled the cap?" mechanism question is NOT answered.** The hand-curated 30-event sample is too small and too collinear (FS regime ≈ "made a star move within 2 years") to identify allocation effects independently of regime via standard regression methods.

**However:** Path D does confirm that the univariate pattern is consistent with Path B's trajectory-shape interpretation. The mechanism inside the window is NOT "did the team make a star move" — that's the regime classification itself. The mechanism is more upstream: what determined the team's TRAJECTORY SHAPE (peak at clearance vs trough at clearance)?

The candidate upstream mechanisms — none tested by Path D — are:
- Pre-clearance roster talent quality (already partially captured by previous season's lottery position, which Path C found null)
- Market size / desirability for UFAs
- Ownership commitment to spending
- Front office strategic posture
- Conference / division strength of schedule

A genuinely rigorous follow-up would need:
- A larger event panel (Spotrac scrape, Path D extension)
- An instrument for the FS-vs-SR regime that's exogenous to recovery (e.g., star-injury timing shocks that force tank cycles)
- Cross-sport replication to test whether the bimodality is NBA-specific (Option C from the dig-deeper menu)

---

## Honest narrative for the sports-corpus note

> *Path D asked whether the bimodal phase offset that Paths A-C identified reduces to a simple "did the team make a star move within 2 years of clearance" mechanism. The answer in this sample: maybe, but the regression cannot tell us because regime classification and allocation behavior are nearly collinear by construction (3 of 3 FS-classified teams made at least one star-level move; SR teams mostly didn't).*
>
> *Univariate evidence is consistent with Path B's trajectory-shape interpretation: FS-regime teams decline from t-1 to t+3 (star acquisition coincided with peak, recovery measured against pre-peak baseline is negative); SR-regime teams improve (clearance coincided with trough, recovery is positive). Star-trade events are associated with descending arms (peak then decline), star-UFA events with modest improvement, max extensions with neutral.*
>
> *The regression specifications produce sign-flipped, statistically-significant-but-substantively-uninterpretable coefficients — a textbook multicollinearity pathology when regime and allocation are partialled apart in an n=29 sample. The pre-reg's disposition cascade selects disposition 3 ("allocation does NOT explain regime") because retention is computed by absolute magnitude (498%), but the sign flip means this disposition is not the right substantive read. A Path D v1.1 amendment would re-specify the cascade with sign-preservation.*
>
> *The mechanism inside the window remains unidentified. The follow-up that would actually move the needle is either (a) a Spotrac-scraped panel with full team-season-year dead-money data + synthetic-control method, or (b) cross-sport replication to test whether the bimodality is NBA-specific. Path D's null is honest but not informative; the sports-corpus note flags it as such.*

---

## Companion artifacts

All under `D:/NBA_Cap_Phase/`:
- `data/event_allocation_profile.csv` — committed at pre-fire reference 33f46d8
- `data/path_d_regression_spec_d_a.csv` — allocation-only Spec D-A
- `data/path_d_regression_spec_d_b.csv` — regime + allocation Spec D-B
- `data/path_d_regression_spec_d_c.csv` — interactions Spec D-C
- `data/path_d_retention.json` — retention calculation + disposition selection
- `figures/path_d_allocation_coefs.png` — allocation coefficient bars + regime retention plot
- `figures/path_d_regime_retention.png` — same figure (per pre-reg spec, two output filenames)

---

**End of Path D results.**
