# ============================================================
# Australian NEM demand diagnostics (Jan + Oct 2025)
# Dataset: regions_oct_jan_2025  (pandas DataFrame)
# Plots:
#   1) Ramp rate by hour (mean + 95th pct)
#   2) Ramp rate distribution (hist, Jan vs Oct)
#   3) Daily peak width distribution (>= 95% of daily max)
#   4) Volatility heatmap (date x hour)
#   5) Ramp rate vs volatility scatter
#
# Assumptions:
#   - Data has columns: SETTLEMENTDATE, REGIONID, TOTALDEMAND
#   - Includes only Jan and Oct 2025 (or at least those months)
#   - 5-minute resolution typical of NEM
#
# Notes:
#   - Uses matplotlib only (no seaborn)
#   - Robust handling: duplicates, gaps, non-numeric demand, timezone-naive
# ============================================================

#%%
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ----------------------------
# 0) Validate and copy data
# ----------------------------
#%%
df = pd.read_csv("regions_oct_jan_2025.csv", parse_dates= ["SETTLEMENTDATE"])

df.shape,df.columns


#%%
REQUIRED = {"SETTLEMENTDATE", "REGIONID", "TOTALDEMAND"}
missing = REQUIRED - set(df.columns)
if missing:
    raise ValueError(f"Missing required columns: {missing}. Found columns: {list(df.columns)}")

missing
# ----------------------------
# 1) Data cleansing
# ----------------------------

# %%
df["SETTLEMENTDATE"] = pd.to_datetime(df["SETTLEMENTDATE"], errors="coerce")
df["REGIONID"] = df["REGIONID"].astype(str).str.strip()
df["TOTALDEMAND"] = pd.to_numeric(df["TOTALDEMAND"], errors="coerce")

# %%
df[["SETTLEMENTDATE","REGIONID","TOTALDEMAND"]].isna().mean()

df.shape, df["REGIONID"].unique()

df


# %%
##Feature Engineering
df["month_group"] = np.where(df["MONTH"] == "2025-01", "Jan", "Oct")
df["date"] = df["SETTLEMENTDATE"].dt.date
df["hour"] = df["SETTLEMENTDATE"].dt.hour


# %%
df

# %%
dt = (
    df.groupby("REGIONID")["SETTLEMENTDATE"]
      .diff()
      .dt.total_seconds()
      .div(60)
)
dt.describe()

# %%
df = df.sort_values(["REGIONID","SETTLEMENTDATE"]).reset_index(drop=True)
df["ramp_mw_5min"] = df.groupby("REGIONID")["TOTALDEMAND"].diff()
df["abs_ramp_mw_5min"] = df["ramp_mw_5min"].abs()
df["abs_ramp_mw_per_hour"] = df["abs_ramp_mw_5min"] * 12

df[["REGIONID","SETTLEMENTDATE","TOTALDEMAND","ramp_mw_5min","abs_ramp_mw_5min"]].head(10)

# %%
VOL_WINDOW_MINS = 60
WINDOW = int(VOL_WINDOW_MINS / 5)
WINDOW

# %%
df["volatility_mw"] = (
    df.groupby("REGIONID")["TOTALDEMAND"]
      .rolling(window=WINDOW, min_periods=max(3, WINDOW//2))
      .std()
      .reset_index(level=0, drop=True)
)

df["volatility_mw"].describe()

# %%
def add_demand_band(g: pd.DataFrame) -> pd.DataFrame:
    g["demand_band"] = pd.qcut(g["TOTALDEMAND"], q=3, labels=["Low","Normal","High"], duplicates="drop")
    return g

df = df.groupby("REGIONID", group_keys=False).apply(add_demand_band)

df

# ----------------------------
# 1) Plotting
# ----------------------------

# ----------------------------
# 3) Plot 1: Ramp rate by hour (mean + 95th pct)
# ----------------------------
# %%
metric = "abs_ramp_mw_5min"

ramp_hour = (
    df.dropna(subset=[metric])
      .groupby(["REGIONID","month_group","hour"])[metric]
      .agg(mean="mean", p95=lambda x: np.nanpercentile(x, 95))
      .reset_index()
)

regions = sorted(ramp_hour["REGIONID"].unique())
regions

# %%
fig, axes = plt.subplots(len(regions), 1, figsize=(10, 3*len(regions)), sharex=True)
if len(regions) == 1:
    axes = [axes]

for ax, region in zip(axes, regions):
    tmp = ramp_hour[ramp_hour["REGIONID"] == region]
    for mg in ["Jan","Oct"]:
        t = tmp[tmp["month_group"] == mg].sort_values("hour")
        ax.plot(t["hour"], t["mean"], label=f"{mg} mean")
        ax.plot(t["hour"], t["p95"], linestyle="--", label=f"{mg} p95")
    ax.set_title(f"Ramp rate by hour — {region}")
    ax.set_ylabel("MW per 5 min")
    ax.grid(True, alpha=0.3)
    ax.legend()

axes[-1].set_xlabel("Hour of day")
plt.tight_layout()
plt.show()

# ----------------------------
# 3) Plot 2: Ramp rate distribution (hist Jan vs Oct)
# ----------------------------

# %%
for region in regions:
    sub = df[df["REGIONID"] == region].dropna(subset=[metric]).copy()
    cap = np.nanpercentile(sub[metric].values, 99.5)

    jan = sub[sub["month_group"]=="Jan"][metric].values
    octo = sub[sub["month_group"]=="Oct"][metric].values
    jan = jan[jan <= cap]
    octo = octo[octo <= cap]

    plt.figure(figsize=(10,4))
    plt.hist(jan, bins=60, alpha=0.5, density=True, label="Jan")
    plt.hist(octo, bins=60, alpha=0.5, density=True, label="Oct")
    plt.title(f"Ramp distribution (clipped at 99.5th) — {region}")
    plt.xlabel("MW per 5 min")
    plt.ylabel("Density")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

# ----------------------------
# 3) Plot 3: Daily Width Peak Distribution
# ----------------------------
#%%
THRESH_FRAC = 0.95
INTERVAL_MIN = 5

def longest_run_true(x):
    max_run = 0
    run = 0
    for v in x:
        if v:
            run += 1
            max_run = max(max_run, run)
        else:
            run = 0
    return max_run

# %%
peak_rows = []
for (region, day), g in df.groupby(["REGIONID","date"]):
    gd = g.dropna(subset=["TOTALDEMAND"]).sort_values("SETTLEMENTDATE")
    if gd.empty:
        continue
    dmax = gd["TOTALDEMAND"].max()
    thr = THRESH_FRAC * dmax
    mask = (gd["TOTALDEMAND"].values >= thr)

    peak_rows.append({
        "REGIONID": region,
        "date": pd.to_datetime(day),
        "month_group": "Jan" if pd.to_datetime(day).month == 1 else "Oct",
        "daily_max_demand": dmax,
        "peak_width_minutes": longest_run_true(mask) * INTERVAL_MIN
    })

peak_df = pd.DataFrame(peak_rows)
peak_df.head()

# %%
for region in sorted(peak_df["REGIONID"].unique()):
    sub = peak_df[peak_df["REGIONID"] == region]
    jan = sub[sub["month_group"]=="Jan"]["peak_width_minutes"].values
    octo = sub[sub["month_group"]=="Oct"]["peak_width_minutes"].values

    plt.figure(figsize=(10,4))
    bins = np.arange(0, max(sub["peak_width_minutes"].max(), 5) + 10, 10)
    plt.hist(jan, bins=bins, alpha=0.5, label="Jan")
    plt.hist(octo, bins=bins, alpha=0.5, label="Oct")
    plt.title(f"Daily peak width (>=95% of daily max) — {region}")
    plt.xlabel("Minutes (longest consecutive run)")
    plt.ylabel("Days")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

# ----------------------------
# 3) Plot 4: Volatitlity Heat Map
# ----------------------------
# %%
def plot_vol_heatmap(region, month_group):
    sub = df[(df["REGIONID"]==region) & (df["month_group"]==month_group)].dropna(subset=["volatility_mw"]).copy()
    if sub.empty:
        print("No data:", region, month_group)
        return

    agg = sub.groupby(["date","hour"])["volatility_mw"].mean().reset_index()
    agg["date"] = pd.to_datetime(agg["date"])
    pivot = agg.pivot(index="date", columns="hour", values="volatility_mw").sort_index()

    plt.figure(figsize=(12,6))
    plt.imshow(pivot.values, aspect="auto", interpolation="nearest")
    plt.title(f"Volatility heatmap (rolling {VOL_WINDOW_MINS}m std) — {region} {month_group}")
    plt.xlabel("Hour")
    plt.ylabel("Date")
    plt.xticks(np.arange(0,24,1), np.arange(0,24,1))

    y_ticks = np.linspace(0, len(pivot.index)-1, num=min(10, len(pivot.index))).astype(int)
    plt.yticks(y_ticks, [pivot.index[i].strftime("%Y-%m-%d") for i in y_ticks])

    plt.colorbar(label="Volatility (MW)")
    plt.tight_layout()
    plt.show()

for region in regions:
    plot_vol_heatmap(region, "Jan")
    plot_vol_heatmap(region, "Oct")


# ----------------------------
# 3) Plot 5: Ramp vs Volatility Scatter
# ----------------------------
# %%
for region in regions:
    sub = df[df["REGIONID"]==region].dropna(subset=[metric,"volatility_mw"]).copy()
    if sub.empty:
        continue

    cap_x = np.nanpercentile(sub[metric].values, 99.5)
    cap_y = np.nanpercentile(sub["volatility_mw"].values, 99.5)
    sub = sub[(sub[metric] <= cap_x) & (sub["volatility_mw"] <= cap_y)]

    plt.figure(figsize=(9,6))
    for mg in ["Jan","Oct"]:
        t = sub[sub["month_group"]==mg]
        plt.scatter(t[metric], t["volatility_mw"], alpha=0.25, s=10, label=mg)
    plt.title(f"Ramp vs volatility — {region}")
    plt.xlabel("|ΔDemand| (MW per 5 min)")
    plt.ylabel(f"Volatility (rolling {VOL_WINDOW_MINS}m std, MW)")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

#------------------------
#---Stress Composite Index
#------------------------
# %%
def percentile_rank(s: pd.Series) -> pd.Series:
    # rank(pct=True) gives [0,1], but NaNs propagate; keep them.
    return s.rank(pct=True, method="average")

df["level_p"] = df.groupby("REGIONID")["TOTALDEMAND"].transform(percentile_rank)
df["ramp_p"]  = df.groupby("REGIONID")["abs_ramp_mw_5min"].transform(percentile_rank)
df["vol_p"]   = df.groupby("REGIONID")["volatility_mw"].transform(percentile_rank)

df[["level_p","ramp_p","vol_p"]].describe()

# %%
# Weights (baseline)
w_ramp = 0.4
w_vol  = 0.4
w_lvl  = 0.2

# Interaction weight (compound stress)
w_int = 0.2  # set to 0.0 if you want a purely additive index

df["stress_raw"] = (
    w_ramp * df["ramp_p"] +
    w_vol  * df["vol_p"] +
    w_lvl  * df["level_p"] +
    w_int  * (df["ramp_p"] * df["vol_p"])
)

# Rescale to 0–100 within each region for interpretability
# (Region-relative stress score)
df["stress_index"] = (
    df.groupby("REGIONID")["stress_raw"]
      .transform(lambda s: 100 * (s - s.min()) / (s.max() - s.min()))
)


# %%
df["stress_index"].describe(), df.groupby("REGIONID")["stress_index"].describe()

# %%
def stress_band(s: pd.Series) -> pd.Series:
    # 0-80 low/medium, 80-95 high, 95-100 extreme (tweakable)
    # Using percentiles keeps it robust.
    p80, p95 = s.quantile([0.80, 0.95])
    return pd.cut(
        s,
        bins=[-np.inf, p80, p95, np.inf],
        labels=["Low/Normal", "High", "Extreme"]
    )

df["stress_band"] = df.groupby("REGIONID")["stress_raw"].transform(stress_band)
df["stress_band"].value_counts(dropna=False).head(10)

# %%
stress_hour = (
    df.dropna(subset=["stress_index"])
      .groupby(["REGIONID","month_group","hour"])["stress_index"]
      .agg(mean="mean", p95=lambda x: np.nanpercentile(x, 95))
      .reset_index()
)

stress_hour.head()

# %%
# ----------------------------
# Plot 1: Stress by hour-of-day (mean + 95th) — Jan vs Oct, faceted by region
# ----------------------------
stress_hour = (
    df.dropna(subset=["stress_index"])
      .groupby(["REGIONID","month_group","hour"])["stress_index"]
      .agg(mean="mean", p95=lambda x: np.nanpercentile(x, 95))
      .reset_index()
)

fig, axes = plt.subplots(len(regions), 1, figsize=(10, 3*len(regions)), sharex=True)
if len(regions) == 1:
    axes = [axes]

for ax, region in zip(axes, regions):
    tmp = stress_hour[stress_hour["REGIONID"] == region].sort_values("hour")
    for mg in ["Jan","Oct"]:
        t = tmp[tmp["month_group"] == mg]
        ax.plot(t["hour"], t["mean"], label=f"{mg} mean")
        ax.plot(t["hour"], t["p95"], linestyle="--", label=f"{mg} p95")
    ax.set_title(f"Stress index by hour — {region}")
    ax.set_ylabel("Stress (0–100)")
    ax.grid(True, alpha=0.3)
    ax.legend()

axes[-1].set_xlabel("Hour of day")
plt.tight_layout()
plt.show()
# %%
