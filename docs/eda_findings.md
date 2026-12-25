# EDA findings (written by the team, in our own words)

Rule: every statement has a number with its unit and N. Use docs/eda_numbers.md and the figures in results/figures.
Write short sentences. If you are unsure, mark it [Verify]. Delete the prompts in italics when you answer.

## Figure 1 - Overview (Ali)
- What the figure shows: _lowest daily-mean Dst vs lowest hourly Dst; F10.7 range; which years look stormy._
- What it means for modelling: _what does averaging to days do to storms?_

## Figure 2 - Storms per year (Ali)
- What the figure shows: _episodes per year at <= -50 and <= -100 nT; the year of highest F10.7._
- What it means for modelling: _which years make good or poor test years (Split B)?_

## Figure 3 - Autocorrelation (Ali)
- What the figure shows: _lag-1 values for Dst and F10.7; lag 27._
- What it means for modelling: _why does persistence work so well for F10.7 and not for Dst? Which lag/rolling features does this support?_

## Figure 4 - Inputs vs next-day target (Mennatollah)
- What the figure shows: _the strongest inputs for Dst and how fast they fade; the weak inputs for F10.7._
- What it means for modelling: _which inputs and lags do we keep?_

## Figure 5 - What is left after persistence (Mennatollah)
- What the figure shows: _partial correlations for Dst; partial correlations for F10.7 vs the grey noise band._
- What it means for modelling: _which inputs add information beyond the target's own history? Do we expect the solar-wind inputs to help F10.7? (This is the ablation we run in Phase 3-4.)_

## Figure 6 - Storm composites (Mennatollah)
- What the figure shows: _hours before onset at which Bz, Ey and pressure peak; speed change._
- What it means for modelling: _what does a daily-mean model lose compared with an hourly one?_

## Summary (both)
1. Features we trust and why: 
2. What the baselines will look like (persistence numbers for Dst and F10.7): 
3. Biggest risk for Dst: 
4. Biggest risk for F10.7: 
5. Anything to ask the doctor: 
