# FS Regime Decline Case Study (supplementary)

**Status:** Exploratory case study; not pre-registered. Path D univariate showed FS regime mean Δ_NR(t+3 - t-1) = -2.4 (DECLINE). This note unpacks the three FS events narratively.

---

## The three FS events and their decline mechanisms

### LAL 2019-20 — Anthony Davis trade-in (max contract acquisition)

| Lag | Season | Net Rating | Postseason |
|---|---|---|---|
| -2 | 2017-18 | -1.3 | lottery (35-47) |
| -1 | 2018-19 | -1.6 | lottery (37-45) |
| **0** | 2019-20 | **+5.6** | **★ NBA Champion (Bubble title)** |
| +1 | 2020-21 | +2.9 | 1st-round exit (Suns) |
| +2 | 2021-22 | -2.9 | lottery (33-49) |
| +3 | 2022-23 | +0.7 | WCF (lost to Nuggets) |
| +4 | 2023-24 | +0.6 | 1st-round exit (Nuggets) |

**Decline mechanism:** star aging + compounding injuries. AD age progression 26 → 31. LeBron 35 → 39. The roster couldn't be rebuilt around two aging stars on max contracts. One intermediate WCF run at lag 3 doesn't change the overall decline arc — Net Rating fell from +5.6 at clearance year to a band of −2.9 to +0.7 across t+2 / t+3 / t+4.

### TOR 2018-19 — Kawhi trade-in (1-year rental of expiring max)

| Lag | Season | Net Rating | Postseason |
|---|---|---|---|
| -2 | 2016-17 | +4.3 | ECSF (lost to Cavs) |
| -1 | 2017-18 | +7.7 | ECSF (lost to Cavs) |
| **0** | 2018-19 | **+5.8** | **★ NBA Champion (Kawhi)** |
| +1 | 2019-20 | +6.1 | ECSF (lost to Celtics) |
| +2 | 2020-21 | -0.4 | lottery (27-45) |
| +3 | 2021-22 | +2.2 | 1st-round exit (76ers) |
| +4 | 2022-23 | +1.5 | Play-in loss |

**Decline mechanism:** star departure. Kawhi left in summer 2019 (immediately after the title) to LAC in unrestricted free agency. The team stayed surprisingly competitive at t+1 (+6.1, ECSF run without Kawhi via Lowry+Siakam continuity), then crashed at t+2 in the COVID-disrupted season. TOR was ALREADY a contender pre-Kawhi (NR +4.3 / +7.7 at t-2 / t-1, both ECSF appearances) — the Kawhi rental was an upgrade for one title shot, not a rebuild.

### WAS 2016-17 — Wall supermax extension

| Lag | Season | Net Rating | Postseason |
|---|---|---|---|
| -2 | 2014-15 | NaN (pre-2015 b-ref gap) | ECSF (lost to Hawks) |
| -1 | 2015-16 | -0.5 | lottery (41-41 missed) |
| **0** | 2016-17 | **+1.7** | **ECSF (lost to Celtics)** |
| +1 | 2017-18 | +0.4 | 1st-round exit (Raptors) |
| +2 | 2018-19 | -2.7 | lottery (32-50) |
| +3 | 2019-20 | -4.5 | lottery (24-40 bubble) |
| +4 | 2020-21 | -1.6 | 1st-round exit (76ers) |

**Decline mechanism:** failed window + injury catastrophe. Wall tore his Achilles in 2018-19 (lag +2). The supermax extension signed at t+1 (summer 2017) became unmovable dead-cap-on-roster. WAS never advanced past the 2nd round and entered an extended dead-money carry: by 2022 Wall's contract had become a top-3 dead-money problem itself, eventually moved to HOU in February 2022 (lag +5).

---

## What the case study reframes

### FS regime measures CONTENTION WINDOW TIMING, not rebuild recovery

The Path B bimodal-phase-offset story has been treating SR and FS as two regimes of the same mechanism: a phase offset between dead-money clearance and team performance recovery. The case study makes clear they're **two different mechanisms with different clocks**:

- **SR mechanism:** clearance enables a multi-year rebuild that troughs at t=0 and recovers by t+3. "Peak lag = 3" measures rebuild duration.
- **FS mechanism:** clearance enables a contention-window opening that PEAKS at t=0 and declines by t+3. "Peak lag = 0" measures the contention window's onset, not a recovery.

These aren't two regimes of the same phase offset — they're two different processes that both happen to play out within [0, 4] seasons of dead-money clearance. Path B's KS test caught the distributional difference; the case study explains why.

### Title-or-bust hypothesis: confirmed 2-of-3 in the FS sample

The three FS events split:
- LAL 2019: title achieved (lag 1)
- TOR 2018: title achieved (lag 0)
- WAS 2016: failed window (best result was an ECSF appearance)

The FS regime is "team in a competitive window converts freed cap to star acquisition" (Wilson's framing from Path C). What follows is window success-or-failure on a 2-3-year clock. LAL and TOR converted their windows into titles; WAS failed to.

### The fractal recurrence: FS clearance enables FUTURE dead-money carry

WAS 2016 is the cleanest illustration: Wall's supermax extension (the "clearance allocation" at t+1) became the next major dead-money carry by t+3-t+5. The team cleared cap → signed max → max became unmovable → cleared again later.

LAL similar: AD's max extension (signed at t+1) made AD into the next-cycle commitment. AD is now (at t+5) a $40M+/yr aging-star commitment that limits LAL's roster moves.

The arc is self-similar at the team level: clear cap, sign max, max becomes new dead-cap carry, clear again. The phase offset isn't a one-shot reset — it's a recurring cycle on a ~5-year clock.

---

## What this changes about the Sloan-style short note

The headline shifts from "NBA dead-money clearance has a bimodal phase offset" to "NBA dead-money clearance opens two different timing windows depending on whether the team converts the freed cap to a star acquisition (contention window: peak at t=0, decline by t+3) or to draft assets and developmental talent (rebuild window: trough at t=0, recovery by t+3). These are not two regimes of one mechanism but two mechanisms entirely, and the same team can cycle between them on a ~5-year clock."

The bimodality is real, but the framing as "phase offset of recovery" was incomplete. FS doesn't recover — it's already at peak. The phase offset is the peak's DURATION.

---

## Companion artifact

`figures/fs_case_study.png` — three-panel trajectory plot with title/playoff annotations per lag.

---

**End of FS case-study note.**
