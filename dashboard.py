import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="K-Pop Comeback Analytics",
    page_icon="🎵",
    layout="wide"
)

st.title("🎵 K-Pop Comeback Momentum Dashboard")
st.write("South Korea Top 50 Playlist Analysis")

# ==========================================
# LOAD DATA
# ==========================================

try:
    df = pd.read_csv("fandom_input.csv")
    fandom = pd.read_csv("fandom_intensity_leaderboard.csv")
    sustainability = pd.read_csv("period_summary_input.csv")
    metadata = pd.read_csv("unique_song_metadata.csv")

except FileNotFoundError as e:
    st.error(f"Required file not found: {e.filename}")
    st.info("Please check that all CSV files are available.")
    st.stop()

# ==========================================
# DATA CLEANING
# ==========================================

df["date"] = pd.to_datetime(df["date"], errors="coerce")

df["re_entry"] = (
    df["re_entry"]
    .astype(str)
    .str.lower()
    .isin(["true", "1"])
)

df["position"] = pd.to_numeric(
    df["position"], errors="coerce"
)

df["date_gap"] = pd.to_numeric(
    df["date_gap"], errors="coerce"
)

df["momentum_score"] = pd.to_numeric(
    df["momentum_score"], errors="coerce"
)

df["previous_rank"] = pd.to_numeric(
    df["previous_rank"], errors="coerce"
)

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.header("Dashboard Filters")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

artists = sorted(df["artist"].dropna().unique())

selected_artists = st.sidebar.multiselect(
    "Select Artists",
    artists
)

songs = sorted(df["song"].dropna().unique())

selected_songs = st.sidebar.multiselect(
    "Select Songs",
    songs,
    default=songs[:10]
)

reentry_counts = df.groupby("song")["re_entry"].sum()

max_reentries = int(reentry_counts.max())

selected_reentries = st.sidebar.slider(
    "Minimum Re-entry Count",
    min_value=0,
    max_value=max_reentries,
    value=0
)

# ==========================================
# APPLY FILTERS
# ==========================================

filtered_df = df.copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df["date"].dt.date >= date_range[0]) &
        (filtered_df["date"].dt.date <= date_range[1])
    ]

if selected_artists:
    filtered_df = filtered_df[
        filtered_df["artist"].isin(selected_artists)
    ]

if selected_songs:
    filtered_df = filtered_df[
        filtered_df["song"].isin(selected_songs)
    ]

songs_with_reentries = reentry_counts[
    reentry_counts >= selected_reentries
].index

filtered_df = filtered_df[
    filtered_df["song"].isin(songs_with_reentries)
]

# ==========================================
# KPI CALCULATIONS
# ==========================================

comeback_data = filtered_df[
    (filtered_df["entry_type"] == "Comeback") &
    (filtered_df["date_gap"] > 0)
].copy()

comeback_data["rank_recovery_speed"] = (
    comeback_data["previous_rank"] -
    comeback_data["position"]
) / comeback_data["date_gap"]

avg_recovery = comeback_data[
    "rank_recovery_speed"
].mean()

avg_momentum = filtered_df["momentum_score"].mean()

# ==========================================
# KPI METRICS
# ==========================================

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Songs in Dataset",
    filtered_df["song"].nunique()
)

col2.metric(
    "Chart Records",
    len(filtered_df)
)

col3.metric(
    "Re-entries",
    int(filtered_df["re_entry"].sum())
)

col4.metric(
    "Average Momentum",
    round(avg_momentum, 2) if pd.notna(avg_momentum) else 0
)

col5.metric(
    "Rank Recovery Speed",
    round(avg_recovery, 2) if pd.notna(avg_recovery) else 0
)

st.divider()

# ==========================================
# SONG RANK OVER TIME
# ==========================================

st.subheader("📈 Song Rank Over Time")

if not filtered_df.empty:

    fig, ax = plt.subplots(figsize=(12, 6))

    for song in filtered_df["song"].dropna().unique():

        song_data = filtered_df[
            filtered_df["song"] == song
        ].sort_values("date")

        ax.plot(
            song_data["date"],
            song_data["position"],
            marker="o",
            label=song
        )

    ax.invert_yaxis()

    ax.set_title("Song Rank Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Chart Rank (1 = Best)")

    ax.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left",
        fontsize=8
    )

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

else:
    st.warning("No data available for selected filters.")

# ==========================================
# RE-ENTRY TIMELINE
# ==========================================

st.divider()
st.subheader("🔄 Song Re-entry Timeline")

reentry_data = filtered_df[
    filtered_df["re_entry"] == True
].copy()

if not reentry_data.empty:

    reentry_data = reentry_data.sort_values("date")

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.scatter(
        reentry_data["date"],
        reentry_data["song"],
        s=100,
        marker="o"
    )

    ax.set_title("Song Re-entry Timeline")
    ax.set_xlabel("Re-entry Date")
    ax.set_ylabel("Song")

    ax.grid(
        True,
        axis="x",
        linestyle="--",
        alpha=0.5
    )

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.write("Re-entry Records")

    st.dataframe(
        reentry_data[
            ["date", "song", "artist", "position"]
        ],
        use_container_width=True
    )

else:
    st.info("No re-entry records found for selected filters.")

# ==========================================
# COMEBACK MOMENTUM
# ==========================================

st.divider()
st.subheader("🚀 Comeback Momentum")

momentum_data = filtered_df[
    (filtered_df["date_gap"] == 1) &
    (filtered_df["entry_type"] == "Continuous Entry")
].copy()

momentum_data["rank_improvement"] = pd.to_numeric(
    momentum_data["rank_improvement"],
    errors="coerce"
).fillna(0)

if not momentum_data.empty:

    momentum_summary = (
        momentum_data.groupby("song")["rank_improvement"]
        .max()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    st.bar_chart(
        momentum_summary.set_index("song")
    )

    st.write("Top Daily Rank Improvements")

    st.dataframe(
        momentum_summary,
        use_container_width=True
    )

else:
    st.info("No momentum data available for selected filters.")

# ==========================================
# FANDOM INTENSITY LEADERBOARD
# ==========================================

st.divider()
st.subheader("🏆 Fandom Intensity Leaderboard")

if not fandom.empty:

    st.dataframe(
        fandom[
            [
                "song",
                "artist",
                "reentry_count",
                "avg_rank_improvement",
                "avg_retention_days",
                "fandom_intensity_score"
            ]
        ].head(10),
        use_container_width=True
    )

else:
    st.info("Fandom leaderboard is empty.")

st.caption(
    "Fandom intensity is a calculated proxy based on chart behaviour, "
    "not an actual measurement of fan population."
)

# ==========================================
# COMEBACK SUSTAINABILITY
# ==========================================

st.divider()
st.subheader("⏳ Comeback Sustainability")

if not sustainability.empty:

    st.dataframe(
        sustainability,
        use_container_width=True
    )

else:
    st.info("No sustainability data available.")

# ==========================================
# CONTENT ANALYSIS
# ==========================================

st.divider()
st.header("📊 Content Analysis")

# Release Year Analysis

col1, col2 = st.columns(2)

with col1:

    st.subheader("Songs by Release Year")

    metadata["release_year"] = pd.to_datetime(
        metadata["album_release_date"],
        errors="coerce"
    ).dt.year

    year_counts = (
        metadata["release_year"]
        .value_counts()
        .sort_index()
    )

    st.bar_chart(year_counts)

with col2:

    st.subheader("Explicit vs Clean Songs")

    explicit_counts = metadata["is_explicit"].value_counts()

    explicit_counts.index = explicit_counts.index.map({
        False: "Clean",
        True: "Explicit"
    })

    st.bar_chart(explicit_counts)

# ==========================================
# ALBUM TYPE DISTRIBUTION
# ==========================================

st.divider()
st.subheader("💿 Album Type Distribution")

metadata["album_type"] = (
    metadata["album_type"]
    .fillna("Unknown")
)

album_type_counts = metadata["album_type"].value_counts()

st.bar_chart(album_type_counts)

# ==========================================
# ALBUM SIZE ANALYSIS
# ==========================================

st.subheader("📀 Album Size Analysis")

metadata["total_tracks"] = pd.to_numeric(
    metadata["total_tracks"],
    errors="coerce"
)

track_data = metadata.dropna(
    subset=["total_tracks"]
).copy()

if not track_data.empty:

    album_size = (
        track_data.groupby("album_type")["total_tracks"]
        .mean()
        .round(2)
    )

    st.bar_chart(album_size)

    st.write("Average Track Count by Album Type")

    st.dataframe(
        album_size.rename("Average Tracks").reset_index(),
        use_container_width=True
    )

    st.write(
        "Songs with available track-count data:",
        len(track_data)
    )

else:
    st.info("Album track-count data is not available.")

# ==========================================
# METADATA COVERAGE
# ==========================================

st.subheader("📋 Metadata Coverage")

known_types = metadata[
    metadata["album_type"] != "Unknown"
]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Identified Album Types",
    f"{len(known_types)} / {len(metadata)}"
)

col2.metric(
    "Available Track Counts",
    int(metadata["total_tracks"].notna().sum())
)

col3.metric(
    "Unknown Album Types",
    int((metadata["album_type"] == "Unknown").sum())
)

st.caption(
    "Album metadata was enriched using MusicBrainz. "
    "Some records remain unidentified, and track counts "
    "may differ from Spotify-specific editions."
)

# ==========================================
# FIRST ENTRY VS COMEBACK ANALYSIS
# ==========================================

st.divider()
st.header("🆕 First Entry vs Comeback Comparison")

comparison = (
    filtered_df[
        filtered_df["entry_type"].isin(
            ["First Entry", "Comeback"]
        )
    ]
    .groupby("entry_type")
    .agg(
        total_records=("song", "count"),
        average_momentum=("momentum_score", "mean"),
        average_rank=("position", "mean")
    )
    .reindex(["First Entry", "Comeback"])
    .reset_index()
)

comparison = comparison.rename(
    columns={"entry_type": "Entry Type"}
)

st.dataframe(
    comparison[
        [
            "Entry Type",
            "total_records",
            "average_momentum",
            "average_rank"
        ]
    ].round(2),
    use_container_width=True
)

st.subheader("Average Momentum Comparison")

chart_data = comparison.set_index(
    "Entry Type"
)["average_momentum"]

st.bar_chart(chart_data)

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.success("Dashboard loaded successfully!")

st.caption(
    "K-Pop Comeback Momentum, Chart Re-Entry, "
    "and Fandom Intensity Analysis | South Korea Top 50"
)