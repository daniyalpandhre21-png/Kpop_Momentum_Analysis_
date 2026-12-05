🎵 K-Pop Comeback Momentum Analytics Dashboard

Project Overview

This project analyzes the comeback momentum, chart re-entry patterns, chart sustainability, and fandom intensity of songs in South Korea’s Top 50 Spotify playlist.

The project uses Python for data analysis and Streamlit to build an interactive analytics dashboard.

Project Objectives

* Analyze song chart performance over time.
* Identify songs that re-enter the chart.
* Measure comeback momentum.
* Analyze chart sustainability.
* Calculate a fandom intensity proxy.
* Explore album and content-related patterns.

Features

* Interactive Streamlit dashboard
* Song Rank Over Time Analysis
* Song Re-entry Timeline
* Comeback Momentum Analysis
* Fandom Intensity Leaderboard
* Comeback Sustainability Analysis
* Content Analysis
* Album Type Distribution
* Album Size Analysis
* First Entry vs Comeback Comparison

Technologies Used

* Python
* Pandas
* NumPy
* Streamlit
* Matplotlib
* Seaborn
* MusicBrainz

Dataset

Source: Kaggle – Top Spotify Songs in 73 Countries (Daily Updated)

The project focuses on South Korea (KR) chart records.

Project Structure

Kpop_Momentum_Analysis/
│
├── main.py
├── dashboard.py
├── fetch_album_metadata.py
├── update_album_types.py
├── fandom_analysis.py
├── data_validation.py
│
├── south_korea_top50.csv
├── south_korea_cleaned.csv
├── unique_song_metadata.csv
├── universal_top_spotify_songs.csv
│
├── Research_Paper.docx
├── Executive_Summary.docx
│
└── screenshots/

Other generated analysis files and reports are also included in the project folder.

Installation and Setup

1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

2. Open the project folder

cd Kpop_Momentum_Analysis

3. Install required libraries

pip install pandas numpy streamlit matplotlib seaborn musicbrainzngs

4. Run the analysis

python main.py

5. Launch the dashboard

python -m streamlit run dashboard.py

Research Note

The momentum score and fandom intensity score are custom analytical measures developed for this project.

Fandom intensity is a proxy based on chart performance indicators and does not represent actual fan population.

Album metadata was supplemented using MusicBrainz. Some metadata may be unavailable or may correspond to a different release edition.

Project Deliverables

* Python analysis scripts
* Interactive Streamlit dashboard
* Research Paper
* Executive Summary
* Dashboard screenshots
* Data analysis reports

Conclusion

This project demonstrates how Python-based data analysis and interactive visualization can be used to understand music chart performance, comeback trends, and song popularity patterns.