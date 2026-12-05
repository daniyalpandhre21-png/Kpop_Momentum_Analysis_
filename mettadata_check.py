import pandas as pd

df = pd.read_csv("fandom_input.csv")

print("\n--- ALL AVAILABLE COLUMNS ---")
print(df.columns.tolist())

print("\n--- SAMPLE SONG METADATA ---")

columns = [
    col for col in [
        "song",
        "artist",
        "spotify_id",
        "album",
        "album_name",
        "album_type",
        "total_tracks",
        "is_explicit"
    ]
    if col in df.columns
]

print(df[columns].head(10).to_string(index=False))

print("\n--- MISSING VALUE COUNT ---")
print(df[columns].isnull().sum())

print("\nMetadata check completed!")


# Create unique song metadata file

metadata_df = df.drop_duplicates(
    subset=["spotify_id"]
).copy()

metadata_columns = [
    "spotify_id",
    "song",
    "artist",
    "album_name",
    "album_release_date",
    "is_explicit"
]

metadata_df = metadata_df[metadata_columns]

metadata_df.to_csv(
    "unique_song_metadata.csv",
    index=False
)

print("\nUnique songs:", len(metadata_df))

print("Unique metadata file saved successfully!")

print("\nAlbum metadata preview:")
print(metadata_df[["song", "album_name", "album_release_date"]].head(10))


metadata_df["album_type"] = "Unknown"
metadata_df["total_tracks"] = pd.NA

metadata_df.to_csv("unique_song_metadata.csv", index=False)

print("Metadata file updated!")
print(metadata_df.head())

# Album release year analysis

metadata_df["album_release_date"] = pd.to_datetime(
    metadata_df["album_release_date"],
    errors="coerce"
)

metadata_df["release_year"] = (
    metadata_df["album_release_date"].dt.year
)

print("\nRelease Year Analysis:")
print(metadata_df["release_year"].value_counts().sort_index())

print("\nExplicit vs Clean Songs:")
print(metadata_df["is_explicit"].value_counts())

print("\nAlbum Metadata Summary:")
print(metadata_df[
    ["album_name", "album_type", "total_tracks"]
].head(10))

import matplotlib.pyplot as plt

# Release year chart
year_counts = metadata_df["release_year"].value_counts().sort_index()

plt.figure(figsize=(8, 5))
year_counts.plot(kind="bar")
plt.title("Songs by Album Release Year")
plt.xlabel("Release Year")
plt.ylabel("Number of Songs")
plt.tight_layout()
plt.savefig("release_year_analysis.png")
plt.close()

# Explicit vs Clean chart
explicit_counts = metadata_df["is_explicit"].value_counts()

plt.figure(figsize=(6, 5))
explicit_counts.plot(kind="bar")
plt.title("Explicit vs Clean Songs")
plt.xlabel("Song Type")
plt.ylabel("Number of Songs")
plt.tight_layout()
plt.savefig("explicit_vs_clean.png")
plt.close()

print("Content analysis charts saved successfully!")