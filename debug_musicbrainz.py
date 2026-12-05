import musicbrainzngs

musicbrainzngs.set_useragent(
    "KpopMomentumAnalysis",
    "1.0",
    "student-project"
)

result = musicbrainzngs.search_releases(
    release="IM HERO",
    limit=1
)

release_id = result["release-list"][0]["id"]

details = musicbrainzngs.get_release_by_id(
    release_id,
    includes=["recordings", "release-groups"]
)

print(details["release"].get("release-group"))

import pandas as pd
import musicbrainzngs
import time

musicbrainzngs.set_useragent(
    "KpopMomentumAnalysis",
    "1.0",
    "student-project"
)

df = pd.read_csv("unique_song_metadata.csv")

# Only records with saved MusicBrainz IDs
matched = df[
    df["musicbrainz_release_id"].notna()
    & (df["musicbrainz_release_id"] != "")
]

# Fetch each unique release only once
release_ids = matched["musicbrainz_release_id"].unique()

print("Unique releases to update:", len(release_ids))

type_lookup = {}

for release_id in release_ids:
    try:
        details = musicbrainzngs.get_release_by_id(
            release_id,
            includes=["release-groups"]
        )

        release = details["release"]
        group = release.get("release-group", {})

        album_type = group.get("primary-type", "Unknown")

        type_lookup[release_id] = album_type

        print(release.get("title"), ":", album_type)

    except Exception as e:
        print("Error:", release_id, e)

    time.sleep(1.1)

# Update matching rows
for index, row in df.iterrows():
    release_id = row["musicbrainz_release_id"]

    if pd.notna(release_id) and release_id in type_lookup:
        df.at[index, "album_type"] = type_lookup[release_id]

df.to_csv("unique_song_metadata.csv", index=False)

print("\nAlbum type update completed!")
print(df["album_type"].value_counts())