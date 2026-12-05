import pandas as pd

# Load required data
df_korea = pd.read_csv("fandom_input.csv")
period_summary = pd.read_csv("period_summary_input.csv")

# Convert re_entry to numeric
df_korea["re_entry"] = pd.to_numeric(
    df_korea["re_entry"], errors="coerce"
).fillna(0)

df_korea["rank_improvement"] = pd.to_numeric(
    df_korea["rank_improvement"], errors="coerce"
).fillna(0)

# Re-entry count
reentry_score = (
    df_korea.groupby(["spotify_id", "song", "artist"])["re_entry"]
    .sum()
    .reset_index(name="reentry_count")
)

# Average rank improvement
positive_rank_gain = df_korea[
    df_korea["rank_improvement"] > 0
]

rank_gain_score = (
    positive_rank_gain.groupby("spotify_id")["rank_improvement"]
    .mean()
    .reset_index(name="avg_rank_improvement")
)

# Average retention
retention_score = (
    period_summary.groupby("spotify_id")["retention_days"]
    .mean()
    .reset_index(name="avg_retention_days")
)

# Average volatility
volatility_score = (
    period_summary.groupby("spotify_id")["rank_volatility"]
    .mean()
    .reset_index(name="avg_rank_volatility")
)

# Merge data
fandom_df = reentry_score.merge(
    rank_gain_score, on="spotify_id", how="left"
)

fandom_df = fandom_df.merge(
    retention_score, on="spotify_id", how="left"
)

fandom_df = fandom_df.merge(
    volatility_score, on="spotify_id", how="left"
)

fandom_df = fandom_df.fillna(0)

# Normalize scores
def normalize_score(series):
    if series.max() == series.min():
        return series * 0

    return (
        (series - series.min())
        / (series.max() - series.min())
    ) * 100

fandom_df["reentry_normalized"] = normalize_score(
    fandom_df["reentry_count"]
)

fandom_df["rank_gain_normalized"] = normalize_score(
    fandom_df["avg_rank_improvement"]
)

fandom_df["retention_normalized"] = normalize_score(
    fandom_df["avg_retention_days"]
)

fandom_df["volatility_normalized"] = normalize_score(
    fandom_df["avg_rank_volatility"]
)

fandom_df["stability_score"] = (
    100 - fandom_df["volatility_normalized"]
)

# Final score
fandom_df["fandom_intensity_score"] = (
    fandom_df["reentry_normalized"] * 0.35
    + fandom_df["rank_gain_normalized"] * 0.30
    + fandom_df["retention_normalized"] * 0.25
    + fandom_df["stability_score"] * 0.10
)

# Leaderboard
fandom_leaderboard = fandom_df.sort_values(
    "fandom_intensity_score",
    ascending=False
)

print("\n--- FANDOM INTENSITY LEADERBOARD ---")

print(
    fandom_leaderboard[
        [
            "song",
            "artist",
            "reentry_count",
            "avg_rank_improvement",
            "avg_retention_days",
            "fandom_intensity_score"
        ]
    ].head(10)
)

fandom_leaderboard.to_csv(
    "fandom_intensity_leaderboard.csv",
    index=False
)

print("\nFandom analysis completed!")

import matplotlib.pyplot as plt
import seaborn as sns

# Select top 10 songs
top_10_fandom = fandom_leaderboard.head(10).copy()

# Create song label
top_10_fandom["song_label"] = (
    top_10_fandom["song"] + " - " + top_10_fandom["artist"]
)

# Plot leaderboard
plt.figure(figsize=(12, 7))

sns.barplot(
    data=top_10_fandom,
    x="fandom_intensity_score",
    y="song_label"
)

plt.title("Top 10 Songs by Fandom Intensity Proxy")
plt.xlabel("Fandom Intensity Score")
plt.ylabel("Song")

plt.tight_layout()
plt.savefig("fandom_intensity_top10.png")
plt.show()

print("Fandom leaderboard chart saved!")