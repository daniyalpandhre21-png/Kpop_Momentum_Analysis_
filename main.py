import pandas as pd

df = pd.read_csv("universal_top_spotify_songs.csv")

# Filter South Korea data
df_korea = df[df["country"] == "KR"].copy()

print("\nSouth Korea Dataset Shape:")
print(df_korea.shape)

# Count songs for each date
print("\nSongs per Date:")
print(df_korea.groupby("snapshot_date").size())

# Save South Korea dataset
df_korea.to_csv("south_korea_top50.csv", index=False)

print("\nSouth Korea dataset saved successfully!")

# Check duplicate records
print("\nDuplicate Rows:")
print(df_korea.duplicated().sum())

# Check missing values
print("\nMissing Values:")
print(df_korea.isnull().sum())

# Check duplicate songs on same date
print("\nDuplicate Songs on Same Date:")
print(
    df_korea.duplicated(
        subset=["snapshot_date", "spotify_id"]
    ).sum()
)
# Rename columns according to project requirements
df_korea.rename(columns={
    "name": "song",
    "artists": "artist",
    "daily_rank": "position",
    "snapshot_date": "date"
}, inplace=True)

# Convert duration from milliseconds to minutes
df_korea["duration_minutes"] = (
    df_korea["duration_ms"] / 60000
)

# Check updated columns
print("\nUpdated Columns:")
print(df_korea.columns.tolist())

# Display selected data
print("\nProject Dataset Preview:")
print(
    df_korea[
        ["date", "position", "song", "artist",
         "popularity", "duration_minutes"]
    ].head()
)

# Save cleaned dataset
df_korea.to_csv("south_korea_cleaned.csv", index=False)

print("\nCleaned dataset saved successfully!")

# Sort data by song and date
df_korea = df_korea.sort_values(
    by=["spotify_id", "date"]
)

# Check song chart history
print("\nSong Chart History:")

print(
    df_korea[
        ["date", "song", "artist", "position"]
    ].head(10)
)

# Step 11.2 - Detect chart entries and re-entries

# Convert date column to datetime
df_korea["date"] = pd.to_datetime(df_korea["date"])

# Sort songs by ID and date
df_korea = df_korea.sort_values(
    by=["spotify_id", "date"]
).copy()

# Get previous chart date for each song
df_korea["previous_date"] = (
    df_korea.groupby("spotify_id")["date"].shift(1)
)

# Calculate gap between appearances
df_korea["date_gap"] = (
    df_korea["date"] - df_korea["previous_date"]
).dt.days

# Mark re-entry when gap is greater than 1 day
df_korea["re_entry"] = (
    df_korea["date_gap"] > 1
)

# Count re-entries for each song
re_entry_count = (
    df_korea.groupby(
        ["spotify_id", "song", "artist"]
    )["re_entry"]
    .sum()
    .reset_index(name="re_entry_count")
)

# Display songs with re-entries
print("\nSongs with Chart Re-Entries:")

print(
    re_entry_count[
        re_entry_count["re_entry_count"] > 0
    ].sort_values(
        by="re_entry_count",
        ascending=False
    ).head(10)
)

# Step 11.3 - Re-entry summary

total_songs = df_korea["spotify_id"].nunique()

songs_with_reentry = (
    re_entry_count[
        re_entry_count["re_entry_count"] > 0
    ]["spotify_id"].nunique()
)

total_reentries = re_entry_count["re_entry_count"].sum()

print("\n--- RE-ENTRY SUMMARY ---")
print("Total Unique Songs:", total_songs)
print("Songs with Re-entry:", songs_with_reentry)
print("Total Re-entries:", total_reentries)

if total_songs > 0:
    reentry_percentage = (
        songs_with_reentry / total_songs
    ) * 100

    print(
        "Songs with Re-entry Percentage:",
        round(reentry_percentage, 2), "%"
    )


# Step 12.2 - Correct Rank Improvement

# Ensure position is numeric
df_korea["position"] = pd.to_numeric(
    df_korea["position"],
    errors="coerce"
)

# Sort by song and date
df_korea = df_korea.sort_values(
    ["spotify_id", "date"]
).copy()

# Previous rank and previous date
df_korea["previous_rank"] = (
    df_korea.groupby("spotify_id")["position"].shift(1)
)

df_korea["previous_date"] = (
    df_korea.groupby("spotify_id")["date"].shift(1)
)

# Calculate date gap
df_korea["date_gap"] = (
    df_korea["date"] - df_korea["previous_date"]
).dt.days

# Rank improvement only for consecutive days
df_korea["rank_improvement"] = (
    df_korea["previous_rank"] - df_korea["position"]
).where(df_korea["date_gap"] == 1)

print("\n--- TOP RANK IMPROVEMENTS ---")

print(
    df_korea[
        ["date", "song", "position",
         "previous_rank", "rank_improvement"]
    ]
    .sort_values(
        "rank_improvement",
        ascending=False
    )
    .head(10)
)

# Step 12.3 - Popularity Change

# Ensure popularity is numeric
df_korea["popularity"] = pd.to_numeric(
    df_korea["popularity"],
    errors="coerce"
)

# Previous popularity score
df_korea["previous_popularity"] = (
    df_korea.groupby("spotify_id")["popularity"].shift(1)
)

# Calculate popularity change
df_korea["popularity_change"] = (
    df_korea["popularity"]
    - df_korea["previous_popularity"]
)

print("\n--- POPULARITY CHANGE ---")

print(
    df_korea[
        ["date", "song", "popularity",
         "previous_popularity", "popularity_change"]
    ].tail(10)
)


# ==========================================
# STEP 12.4 - IMPROVED COMEBACK MOMENTUM
# ==========================================

# Rank improvement for both consecutive days and comeback days
df_korea["momentum_rank_improvement"] = (
    df_korea["previous_rank"] - df_korea["position"]
).where(df_korea["previous_rank"].notna())

# Popularity change per day between chart appearances
df_korea["popularity_change_rate"] = (
    df_korea["popularity_change"] / df_korea["date_gap"]
).where(df_korea["date_gap"] > 0)

# Fill missing values for first appearances
df_korea["momentum_rank_improvement"] = (
    df_korea["momentum_rank_improvement"].fillna(0)
)

df_korea["popularity_change_rate"] = (
    df_korea["popularity_change_rate"].fillna(0)
)

# Calculate momentum score
# 70% rank improvement + 30% popularity change rate
df_korea["momentum_score"] = (
    df_korea["momentum_rank_improvement"] * 0.7
    + df_korea["popularity_change_rate"] * 0.3
)

# Identify entry type
df_korea["entry_type"] = "Continuous Entry"

df_korea.loc[
    df_korea["previous_date"].isna(),
    "entry_type"
] = "First Entry"

df_korea.loc[
    df_korea["date_gap"] > 1,
    "entry_type"
] = "Comeback"

print("\n--- COMEBACK MOMENTUM RESULTS ---")

print(
    df_korea[
        [
            "date",
            "song",
            "entry_type",
            "previous_rank",
            "position",
            "momentum_rank_improvement",
            "popularity_change_rate",
            "momentum_score"
        ]
    ].sort_values(
        "momentum_score",
        ascending=False
    ).head(15)
)

# Save updated data
df_korea.to_csv("fandom_input.csv", index=False)

print("\nImproved comeback momentum analysis completed!")

# ==========================================
# STEP 13 - MOMENTUM SUSTAINABILITY ANALYSIS
# ==========================================

# Convert date and rank to correct data types
df_korea["date"] = pd.to_datetime(df_korea["date"])

df_korea["position"] = pd.to_numeric(
    df_korea["position"],
    errors="coerce"
)

# Sort songs by ID and date
df_korea = df_korea.sort_values(
    ["spotify_id", "date"]
).copy()


# ------------------------------------------
# 1. IDENTIFY CHART PERIODS
# ------------------------------------------

# Calculate gap between consecutive appearances
df_korea["date_gap"] = (
    df_korea.groupby("spotify_id")["date"]
    .diff()
    .dt.days
)

# New chart period starts after a gap greater than 1 day
df_korea["new_chart_period"] = (
    df_korea["date_gap"] > 1
)

# Assign chart period number to each song
df_korea["chart_period"] = (
    df_korea.groupby("spotify_id")["new_chart_period"]
    .cumsum()
)


# ------------------------------------------
# 2. RETENTION DAYS
# ------------------------------------------

# Count days retained in each chart period
df_korea["retention_days"] = (
    df_korea.groupby(
        ["spotify_id", "chart_period"]
    )["date"]
    .transform("nunique")
)


# ------------------------------------------
# 3. PEAK RANK
# ------------------------------------------

# Best rank achieved during each chart period
df_korea["peak_rank"] = (
    df_korea.groupby(
        ["spotify_id", "chart_period"]
    )["position"]
    .transform("min")
)


# ------------------------------------------
# 4. RANK VOLATILITY
# ------------------------------------------

# Standard deviation of rank during each period
df_korea["rank_volatility"] = (
    df_korea.groupby(
        ["spotify_id", "chart_period"]
    )["position"]
    .transform("std")
    .fillna(0)
)


# ------------------------------------------
# 5. CREATE PERIOD SUMMARY
# ------------------------------------------

period_summary = (
    df_korea.groupby(
        ["spotify_id", "song", "artist", "chart_period"]
    )
    .agg(
        entry_date=("date", "min"),
        last_chart_date=("date", "max"),
        retention_days=("date", "nunique"),
        peak_rank=("position", "min"),
        first_rank=("position", "first"),
        last_rank=("position", "last"),
        rank_volatility=("position", "std")
    )
    .reset_index()
)

# Fill volatility for songs with only one observation
period_summary["rank_volatility"] = (
    period_summary["rank_volatility"].fillna(0)
)


# ------------------------------------------
# 6. RANK DECAY AFTER PEAK
# ------------------------------------------

# Positive value means rank became worse after peak
period_summary["rank_decay_from_peak"] = (
    period_summary["last_rank"]
    - period_summary["peak_rank"]
)


# ------------------------------------------
# 7. FIRST ENTRY VS COMEBACK
# ------------------------------------------

period_summary["period_type"] = (
    period_summary["chart_period"]
    .apply(
        lambda x: "First Entry"
        if x == 0
        else "Comeback"
    )
)


# ------------------------------------------
# 8. COMEBACK SUSTAINABILITY SUMMARY
# ------------------------------------------

comeback_summary = period_summary[
    period_summary["period_type"] == "Comeback"
].copy()

print("\n--- COMEBACK SUSTAINABILITY ---")

print(
    comeback_summary[
        [
            "song",
            "artist",
            "entry_date",
            "retention_days",
            "peak_rank",
            "rank_decay_from_peak",
            "rank_volatility"
        ]
    ].head(15)
)


# ------------------------------------------
# 9. OVERALL SUSTAINABILITY KPIs
# ------------------------------------------

print("\n--- SUSTAINABILITY KPIs ---")

print(
    "Total Chart Periods:",
    len(period_summary)
)

print(
    "Total Comeback Periods:",
    len(comeback_summary)
)

if len(comeback_summary) > 0:

    print(
        "Average Comeback Retention Days:",
        round(
            comeback_summary["retention_days"].mean(),
            2
        )
    )

    print(
        "Average Peak Rank:",
        round(
            comeback_summary["peak_rank"].mean(),
            2
        )
    )

    print(
        "Average Rank Decay:",
        round(
            comeback_summary["rank_decay_from_peak"].mean(),
            2
        )
    )

    print(
        "Average Rank Volatility:",
        round(
            comeback_summary["rank_volatility"].mean(),
            2
        )
    )


# ------------------------------------------
# 10. SAVE RESULTS
# ------------------------------------------

period_summary.to_csv(
    "chart_period_sustainability.csv",
    index=False
)

comeback_summary.to_csv(
    "comeback_sustainability.csv",
    index=False
)

print("\nSustainability analysis completed!")
print("Results saved successfully!")


# ==========================================
# STEP 14 - DURATION VS MOMENTUM ANALYSIS
# ==========================================

import matplotlib.pyplot as plt
import seaborn as sns

# Ensure duration and momentum are numeric
df_korea["duration_minutes"] = pd.to_numeric(
    df_korea["duration_minutes"],
    errors="coerce"
)

df_korea["momentum_score"] = pd.to_numeric(
    df_korea["momentum_score"],
    errors="coerce"
)

# Remove missing values
duration_data = df_korea[
    ["duration_minutes", "momentum_score"]
].dropna()

# ------------------------------------------
# 1. CORRELATION
# ------------------------------------------

correlation = duration_data[
    "duration_minutes"
].corr(
    duration_data["momentum_score"]
)

print("\n--- DURATION VS MOMENTUM ---")

print(
    "Correlation:",
    round(correlation, 3)
)

# ------------------------------------------
# 2. SCATTER PLOT
# ------------------------------------------

plt.figure(figsize=(10, 6))

sns.scatterplot(
    data=duration_data,
    x="duration_minutes",
    y="momentum_score"
)

plt.title("Song Duration vs Momentum Score")
plt.xlabel("Song Duration (Minutes)")
plt.ylabel("Momentum Score")

plt.tight_layout()
plt.savefig("duration_vs_momentum.png")

plt.show()

# ------------------------------------------
# 3. DURATION GROUP ANALYSIS
# ------------------------------------------

duration_data["duration_group"] = pd.cut(
    duration_data["duration_minutes"],
    bins=[0, 2.5, 3.5, 10],
    labels=["Short", "Medium", "Long"]
)

duration_summary = (
    duration_data.groupby(
        "duration_group",
        observed=False
    )["momentum_score"]
    .mean()
    .reset_index(name="average_momentum")
)

print("\n--- DURATION GROUP SUMMARY ---")

print(duration_summary)

# Save results
duration_summary.to_csv(
    "duration_momentum_summary.csv",
    index=False
)

print("\nDuration analysis completed!")

df_korea.to_csv("fandom_input.csv", index=False)
period_summary.to_csv("period_summary_input.csv", index=False)

print("Fandom input files saved!")


print(
    df_korea[df_korea["entry_type"] == "Comeback"][
        ["song", "previous_rank", "position",
         "momentum_rank_improvement",
         "popularity_change_rate", "momentum_score"]
    ].head(15)
)

# ==========================================
# STEP 15 - FIRST ENTRY VS COMEBACK
# ==========================================

entry_comparison = (
    df_korea.groupby("entry_type")
    .agg(
        total_entries=("song", "count"),
        average_momentum=("momentum_score", "mean"),
        average_rank=("position", "mean"),
        average_popularity_change=(
            "popularity_change_rate", "mean"
        )
    )
    .reset_index()
)

print("\n--- FIRST ENTRY VS COMEBACK ---")
print(entry_comparison)

entry_comparison.to_csv(
    "first_entry_vs_comeback.csv",
    index=False
)

print("\nEntry comparison saved successfully!")

# ==========================================
# STEP 16 - CONTENT METADATA VALIDATION
# ==========================================

metadata_columns = [
    "album_type",
    "total_tracks",
    "is_explicit",
    "duration_minutes"
]

print("\n--- CONTENT METADATA CHECK ---")

for column in metadata_columns:
    if column in df_korea.columns:
        print(
            column,
            "Available:",
            df_korea[column].notna().sum(),
            "Missing:",
            df_korea[column].isna().sum()
        )
    else:
        print(column, "Not Available")

print("\nMetadata validation completed!")

# ==========================================
# STEP 18 - FINAL PROJECT OUTPUT CHECK
# ==========================================

import os

required_files = [
    "south_korea_cleaned.csv",
    "fandom_input.csv",
    "period_summary_input.csv",
    "chart_period_sustainability.csv",
    "comeback_sustainability.csv",
    "duration_momentum_summary.csv",
    "first_entry_vs_comeback.csv",
    "fandom_intensity_leaderboard.csv",
    "final_data_validation_report.csv"
]

print("\n--- FINAL PROJECT FILE CHECK ---")

for file in required_files:
    if os.path.exists(file):
        print("FOUND:", file)
    else:
        print("MISSING:", file)

# ==========================================
# STEP 20 - RANK RECOVERY SPEED KPI
# ==========================================

comeback_data = df_korea[
    df_korea["entry_type"] == "Comeback"
].copy()

comeback_data["rank_recovery"] = (
    comeback_data["previous_rank"]
    - comeback_data["position"]
)

comeback_data["rank_recovery_speed"] = (
    comeback_data["rank_recovery"]
    / comeback_data["date_gap"]
)

print("\n--- RANK RECOVERY SPEED ---")

print(
    comeback_data[
        [
            "song",
            "previous_rank",
            "position",
            "date_gap",
            "rank_recovery",
            "rank_recovery_speed"
        ]
    ].head(15)
)

print(
    "\nAverage Rank Recovery Speed:",
    round(
        comeback_data["rank_recovery_speed"].mean(),
        2
    )
)

comeback_data.to_csv(
    "rank_recovery_speed.csv",
    index=False
)

print("\nRank Recovery Speed analysis saved!")