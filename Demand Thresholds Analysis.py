#%%
import pandas as pd



# %%
data = pd.read_csv("regions_oct_jan_2025.csv", parse_dates= ["SETTLEMENTDATE"])

# %%
data["REGIONID"].unique()

# %%
# Add time features
data["hour"] = data["SETTLEMENTDATE"].dt.hour
data["date"] = data["SETTLEMENTDATE"].dt.date

# %%
data["regime"] = (
    data
    .groupby(["MONTH", "REGIONID"])["TOTALDEMAND"]
    .transform(lambda s: pd.qcut(
        s,
        q=3,
        labels=["Oversupply", "Normal", "Scarcity"]
    ))
)

# %%
tod = (
    data
    .groupby(["MONTH", "REGIONID", "hour", "regime"])
    .size()
    .rename("intervals")
    .reset_index()
)

tod["share"] = tod.groupby(
    ["MONTH", "REGIONID", "hour"]
)["intervals"].transform(lambda s: s / s.sum())


# %%
print(tod)

# %%
def transition_matrix(df):
    df = df.sort_values("SETTLEMENTDATE").copy()
    df["next"] = df["regime"].shift(-1)
    return pd.crosstab(
        df["regime"],
        df["next"],
        normalize="index"
    )

#%%
transition_matrix(
    data[(data["REGIONID"] == "NSW1") & (data["MONTH"] == "2025-01")]
)


transition_matrix(
    data[(data["REGIONID"] == "NSW1") & (data["MONTH"] == "2025-10")]
)


transition_matrix(
    data[(data["REGIONID"] == "QLD1") & (data["MONTH"] == "2025-01")]
)

transition_matrix(
    data[(data["REGIONID"] == "NSW1") & (data["MONTH"] == "2025-10")]
)


# %%
import matplotlib.pyplot as plt

nsw_scarcity = tod[
    (tod["REGIONID"] == "NSW1") &
    (tod["regime"] == "Scarcity")
]

nsw_oversupply = tod[
    (tod["REGIONID"] == "NSW1") &
    (tod["regime"] == "Oversupply")
]

qld_scarcity = tod[
    (tod["REGIONID"] == "QLD1") &
    (tod["regime"] == "Scarcity")
]

qld_oversupply = tod[
    (tod["REGIONID"] == "QLD1") &
    (tod["regime"] == "Oversupply")
]

vic_scarcity = tod[
    (tod["REGIONID"] == "VIC1") &
    (tod["regime"] == "Scarcity")
]

vic_oversupply = tod[
    (tod["REGIONID"] == "VIC1") &
    (tod["regime"] == "Oversupply")
]

sa_scarcity = tod[
    (tod["REGIONID"] == "SA1") &
    (tod["regime"] == "Scarcity")
]

sa_oversupply = tod[
    (tod["REGIONID"] == "SA1") &
    (tod["regime"] == "Oversupply")
]


tas_scarcity = tod[
    (tod["REGIONID"] == "TAS1") &
    (tod["regime"] == "Scarcity")
]

tas_oversupply = tod[
    (tod["REGIONID"] == "TAS1") &
    (tod["regime"] == "Oversupply")
]

# %%
pivot_nsw_scarcity = nsw_scarcity.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)

pivot_qld_scarcity = qld_scarcity.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)


pivot_vic_scarcity = vic_scarcity.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)


pivot_sa_scarcity = sa_scarcity.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)


pivot_tas_scarcity = tas_scarcity.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)

#################

pivot_nsw_oversupply = nsw_oversupply.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)

pivot_qld_oversupply = qld_oversupply.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)


pivot_vic_oversupply = vic_oversupply.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)


pivot_sa_oversupply = sa_oversupply.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)


pivot_tas_oversupply = tas_oversupply.pivot(
    index="hour",
    columns="MONTH",
    values="share"
).fillna(0)

# %%
pivot_nsw_scarcity.plot(
    kind="line",
    marker="o"
)

plt.title("NSW Scarcity share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()


pivot_nsw_oversupply.plot(
    kind="line",
    marker="o"
)

plt.title("NSW Oversupply share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()

# %%
pivot_qld_scarcity.plot(
    kind="line",
    marker="o"
)

plt.title("QLD Scarcity share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()


pivot_qld_oversupply.plot(
    kind="line",
    marker="o"
)

plt.title("QLD Oversupply share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()

# %%
pivot_vic_scarcity.plot(
    kind="line",
    marker="o"
)

plt.title("VIC Scarcity share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()


pivot_vic_oversupply.plot(
    kind="line",
    marker="o"
)

plt.title("VIC Oversupply share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()


# %%
pivot_tas_scarcity.plot(
    kind="line",
    marker="o"
)

plt.title("TAS Scarcity share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()


pivot_tas_oversupply.plot(
    kind="line",
    marker="o"
)

plt.title("TAS Oversupply share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()

# %%
pivot_sa_scarcity.plot(
    kind="line",
    marker="o"
)

plt.title("SA Scarcity share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()


pivot_sa_oversupply.plot(
    kind="line",
    marker="o"
)

plt.title("SA Oversupply share by hour: October vs January")
plt.xlabel("Hour of day")
plt.ylabel("Share of 5-minute intervals in Scarcity")
plt.ylim(0, 1)
plt.grid(True)
plt.show()

# %%
import datetime as dt


data[
    (data["REGIONID"] == "NSW1") &
    (data["SETTLEMENTDATE"].dt.date == dt.date(2025, 1, 25))
]
# %%
