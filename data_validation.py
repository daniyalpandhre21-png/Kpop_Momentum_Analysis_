import pandas as pd

# Load South Korea cleaned data
df = pd.read_csv("fandom_input.csv")

print("\n--- DATASET OVERVIEW ---")
print("Total records:", len(df))
print("Unique dates:", df["date"].nunique())
print("Unique songs:", df["song"].nunique())

# Check required project columns
required_columns = [
    "date",
    "position",
    "song",
    "artist",
    "popularity",
    "duration_ms",
    "album_type",
    "total_tracks",
    "is_explicit"
]

print("\n--- REQUIRED COLUMNS CHECK ---")

for column in required_columns:
    if column in df.columns:
        print(column, "Available")
    else:
        print(column, "MISSING")

# Daily record count
df["date"] = pd.to_datetime(df["date"], errors="coerce")

daily_counts = (
    df.groupby(df["date"].dt.date)
    .size()
    .reset_index(name="record_count")
)

print("\n--- RECORDS PER DAY ---")
print(daily_counts.to_string(index=False))

# Dates with incorrect number of records
incorrect_dates = daily_counts[
    daily_counts["record_count"] != 50
]

print("\n--- DATES NOT HAVING 50 RECORDS ---")

if incorrect_dates.empty:
    print("All dates have exactly 50 records.")
else:
    print(incorrect_dates.to_string(index=False))

# Duplicate song records per date
if "spotify_id" in df.columns:
    duplicate_check = df.duplicated(
        subset=["date", "spotify_id"],
        keep=False
    )
else:
    duplicate_check = df.duplicated(
        subset=["date", "song", "artist"],
        keep=False
    )

duplicates = df[duplicate_check]

print("\n--- DUPLICATE SONG-DATE RECORDS ---")
print("Duplicate rows:", len(duplicates))

if not duplicates.empty:
    print(
        duplicates[
            ["date", "song", "artist", "position"]
        ].to_string(index=False)
    )

# Save validation outputs
daily_counts.to_csv(
    "daily_record_validation.csv",
    index=False
)

duplicates.to_csv(
    "duplicate_song_date_records.csv",
    index=False
)

print("\nValidation completed!")


# Investigate extra records on 2023-10-27

target_date = pd.Timestamp("2023-10-27").date()

extra_date_data = df[
    df["date"].dt.date == target_date
].copy()

print("\n--- SONGS ON 2023-10-27 ---")

columns_to_show = [
    "date",
    "position",
    "song",
    "artist"
]

if "spotify_id" in df.columns:
    columns_to_show.append("spotify_id")

print(
    extra_date_data[columns_to_show]
    .sort_values("position")
    .to_string(index=False)
)

print("\nTotal records on 2023-10-27:",
      len(extra_date_data))

print("\nDuplicate song-artist combinations:")

duplicate_songs = extra_date_data[
    extra_date_data.duplicated(
        subset=["song", "artist"],
        keep=False
    )
]

if duplicate_songs.empty:
    print("No duplicate song-artist combinations.")
else:
    print(
        duplicate_songs[columns_to_show]
        .sort_values("position")
        .to_string(index=False)
    )

print("\n--- POSITION CHECK: 2023-10-27 ---")

print(
    extra_date_data[
        ["position", "song", "artist"]
    ].sort_values("position").to_string(index=False)
)

print("\nUnique positions:",
      extra_date_data["position"].nunique())

print("Maximum position:",
      extra_date_data["position"].max())

print("Positions outside Top 50:",
      extra_date_data[
          (extra_date_data["position"] < 1) |
          (extra_date_data["position"] > 50)
      ].shape[0])

# Verify original dataset

original = pd.read_csv("universal_top_spotify_songs.csv")

original["snapshot_date"] = pd.to_datetime(
    original["snapshot_date"],
    errors="coerce"
)

original_27 = original[
    (original["country"] == "KR") &
    (original["snapshot_date"].dt.date == target_date)
].copy()

print("\n--- ORIGINAL DATASET CHECK ---")
print("Original records:", len(original_27))

print("\nDuplicate positions in original dataset:")

print(
    original_27[
        original_27.duplicated(
            subset=["daily_rank"],
            keep=False
        )
    ][["daily_rank", "name", "artists"]]
    .sort_values("daily_rank")
    .to_string(index=False)
)

# Save validation finding

validation_report = pd.DataFrame({
    "Metric": [
        "Total Records",
        "Unique Dates",
        "Unique Songs",
        "Duplicate Song-Date Records",
        "Dates With Exactly 50 Records",
        "Dates With More Than 50 Records",
        "Records on 2023-10-27",
        "Unique Positions on 2023-10-27"
    ],
    "Result": [
        len(df),
        df["date"].nunique(),
        df["song"].nunique(),
        len(duplicates),
        (daily_counts["record_count"] == 50).sum(),
        (daily_counts["record_count"] > 50).sum(),
        len(extra_date_data),
        extra_date_data["position"].nunique()
    ]
})

validation_report.to_csv(
    "final_data_validation_report.csv",
    index=False
)

print("\nFinal validation report saved!")