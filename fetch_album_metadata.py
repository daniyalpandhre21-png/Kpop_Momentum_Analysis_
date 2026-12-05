import pandas as pd
import musicbrainzngs
import time

musicbrainzngs.set_useragent(
    "KpopMomentumAnalysis",
    "1.0",
    "student-project"
)

# Load metadata
df = pd.read_csv("unique_song_metadata.csv")

# Create new columns
df["album_type"] = "Unknown"
df["total_tracks"] = pd.NA
df["musicbrainz_release_id"] = ""

for index, row in df.iterrows():

    album = str(row["album_name"]).strip()

    if not album or album.lower() == "nan":
        continue

    print(f"Searching: {album}")

    try:
        result = musicbrainzngs.search_releases(
            release=album,
            limit=5
        )

        releases = result.get("release-list", [])

        if releases:
            # Select exact album title match only
            exact_matches = [
                r for r in releases
                if r.get("title", "").strip().casefold()
                == album.casefold()
            ]

            if exact_matches:
                release = exact_matches[0]

                release_id = release.get("id", "")

                details = musicbrainzngs.get_release_by_id(
                    release_id,
                    includes=["recordings"]
                )

                release_data = details["release"]

                df.at[index, "musicbrainz_release_id"] = release_id

                df.at[index, "total_tracks"] = len(
                    release_data.get("medium-list", [])
                )

                # Correct track count across all discs
                total = sum(
                    len(medium.get("track-list", []))
                    for medium in release_data.get("medium-list", [])
                )

                df.at[index, "total_tracks"] = total

                # MusicBrainz release group type
            group = release_data.get("release-group", {})
            if group:
                 primary_type = group.get("primary-type")
                 if primary_type:
                     df.at[index, "album_type"] = primary_type
                     print("Matched:", album, total)

            else:
                print("No exact title match:", album)

        else:
            print("Not found:", album)

    except Exception as e:
        print("Error:", album, e)

    # Respect MusicBrainz rate limit
    time.sleep(1.1)

# Save results
df.to_csv("unique_song_metadata.csv", index=False)

print("\nMetadata fetching completed!")
print(df["album_type"].value_counts())
print("Track counts available:", df["total_tracks"].notna().sum())
print("\n--- ALBUM TYPE CHECK ---")
print(df["album_type"].value_counts(dropna=False))

print("\n--- TRACK COUNT CHECK ---")
print(df["total_tracks"].notna().sum(), "out of", len(df))