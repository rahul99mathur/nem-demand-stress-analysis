Demand-Driven Stress and Price Risk in the Australian NEM

A diagnostic analysis using demand dynamics (Jan vs Oct 2025)

1. Executive summary

This project develops a demand-driven stress framework for the Australian National Electricity Market (NEM) and evaluates how well demand dynamics explain price spike risk across regions.

Rather than modelling prices directly, the analysis proceeds in stages:

First, it identifies structural demand stress patterns using ramp rate, volatility, and demand level.

Second, it compresses these mechanisms into a composite stress index.

Finally, it evaluates whether stress — and its components — predict price spike probability.

The key finding is that:

Demand stress is a necessary but not sufficient condition for price spikes, and the binding stress mechanism differs by region.

This result aligns closely with known NEM operational realities and highlights the limits of demand-only price modelling.

2. Motivation and framing

Electricity price spikes are often attributed to “high demand”, but this explanation is incomplete.

From a system perspective, stress arises not only from how high demand gets, but from:

How fast demand changes (ramping stress),

How unstable demand is (volatility),

How close the system is to capacity limits (level).

This project asks:

Can demand dynamics alone explain when the system becomes vulnerable to price spikes — and where do they fail?

To answer this, prices are treated as outcomes, not inputs.

3. Data and scope

Regions: NSW1, QLD1, SA1, VIC1, TAS1

Resolution: 5-minute intervals

Periods analysed: January and October 2025

Inputs:

TOTALDEMAND (MW)

Regional Reference Price (RRP)

Supply-side variables (outages, bids, constraints, FCAS) are intentionally excluded to isolate demand-side effects.

4. Methodology

The analysis is structured deliberately in four stages.

4.1 Stage 1 — Demand regimes and diurnal structure

Initial analysis segmented demand into relative regimes and compared January vs October profiles.

Findings:

All regions exhibit a strong, consistent diurnal demand structure.

Seasonal effects scale demand magnitude but do not change timing.

High-demand periods revert predictably to lower demand.

This establishes that demand behaviour is structured, not random.

4.2 Stage 2 — Demand stress mechanisms

Three demand-driven stress dimensions were modelled:

Ramp rate
Absolute change in demand per 5-minute interval.

Demand volatility
Rolling 60-minute standard deviation of demand.

Demand level
Percentile rank of demand within each region.

Each captures a distinct operational stress mechanism.

Key observations:

Ramp stress concentrates in late afternoon / early evening.

Volatility clusters around peak periods but persists differently by region.

Peak height alone fails to distinguish short spikes from sustained stress.

4.3 Stage 3 — Composite stress index

To synthesise these mechanisms, a composite stress index was defined:

Inputs were percentile-normalised within each region.

Weights were explicitly assigned to encode a definition of stress, not to optimise price prediction.

An interaction term (ramp × volatility) captured compound stress.

The index was used to examine:

Stress timing by hour,

Seasonal differences in tail stress,

Cross-regional coherence.

Key result:

Stress is highly time-structured and consistent across regions; January primarily amplifies tail severity, not timing.

5. Key demand-side findings

From demand data alone, the analysis shows:

Stress is diurnal and predictable
All regions exhibit consistent stress windows, peaking in the late afternoon.

Seasonality affects intensity, not structure
January increases extreme stress severity without changing its timing.

Stress is multi-dimensional
High demand alone is insufficient; ramping speed and volatility materially alter system risk.

These findings are robust to reasonable changes in index weights.

6. Introducing prices as outcomes

Prices were then introduced only as dependent variables.

Two diagnostics were performed:

6.1 Spike probability vs stress deciles

Stress index values were binned into deciles (per region).

Spike probability (RRP ≥ 300) was computed per decile.

Result:

Spike probability generally increases in the highest stress deciles.

The relationship is non-monotonic in mid-deciles.

This indicates that stress increases vulnerability, not certainty, of price spikes.

6.2 Logistic regression on stress components

A logistic regression model was fitted per region:

𝑃
(
Spike
)
=
𝑓
(
ramp
,
volatility
,
level
,
interaction
)
P(Spike)=f(ramp,volatility,level,interaction)

Key findings:

Demand level is the dominant driver of spike risk in all mainland regions.

Ramp and volatility matter conditionally, and their importance differs by region.

Interaction terms are often more informative than individual components.

Tasmania shows minimal explanatory power from demand stress — consistent with hydro dominance.

This confirms that:

There is no single demand-stress mechanism that explains price spikes everywhere.

7. Interpretation

The combined results support three important conclusions:

Demand stress is necessary but not sufficient
Many high-stress periods do not produce spikes due to supply flexibility.

Price formation is region-specific

NSW / VIC: capacity tightness + compound stress

SA: volatility-driven price risk

TAS: demand stress largely irrelevant

Non-monotonicity is expected
Price spikes depend on unobserved supply-side state; demand stress captures exposure, not outcome.

This behaviour reflects real NEM dynamics rather than modelling failure.

8. Limitations

This is intentionally a partial model.

Excluded factors include:

Generator outages

Interconnector constraints

Bidding strategies

FCAS scarcity

Renewable availability

As a result:

The model does not predict prices perfectly.

Residual errors are informative, not noise.

9. Why this work matters

This project demonstrates a disciplined way to move from:

raw demand data
→ system stress diagnostics
→ outcome validation

without conflating definition, mechanism, and prediction.

It shows how far demand-only analysis can go — and where it must stop.

10. Extensions

Natural next steps include:

Conditioning spike risk on hour-of-day

Analysing false positives / false negatives to infer supply constraints

Introducing supply-side variables incrementally

Using stress as a risk signal rather than a price forecast

Final takeaway

Demand does not set prices — but it determines when the system becomes fragile.
Price spikes occur when that fragility meets supply-side failure.