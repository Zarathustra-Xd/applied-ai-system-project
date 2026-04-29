import os
from pathlib import Path

import streamlit as st
import pandas as pd
from dotenv import load_dotenv

from recommender.engine import (
    UserProfile,
    RecommendationResult,
    load_song_catalog,
    rank_songs,
    recommend_with_justification,
)

SONG_CSV_PATH = "data/songs.csv"
TOP_N = 10


def load_environment():
    base_dir = Path(__file__).resolve().parent
    env_path = base_dir / ".env"
    load_dotenv(env_path)
    api_key = os.getenv("GEMINI_API_KEY")
    return api_key, env_path


@st.cache_data
def load_catalog():
    return load_song_catalog(SONG_CSV_PATH)


def build_profile_form(songs):
    genres = sorted({song.genre for song in songs})
    moods = sorted({song.mood for song in songs})

    st.sidebar.header("User profile")
    preferred_genres = st.sidebar.multiselect(
        "Preferred genre(s)", genres, default=genres[:1]
    )
    preferred_mood = st.sidebar.selectbox("Mood", moods, index=0)
    target_energy = st.sidebar.slider(
        "Energy level", 0.0, 1.0, 0.6, 0.01
    )
    era_preference = st.sidebar.text_input(
        "Era preference",
        value="any",
        help="Examples: any, 1990s, 2010-2020, classic, modern",
    )

    if not preferred_genres:
        st.sidebar.error("Select at least one preferred genre.")

    return UserProfile(
        preferred_genres=preferred_genres,
        preferred_mood=preferred_mood,
        target_energy=target_energy,
        era_preference=era_preference,
    )


def recommendation_table(recommendations):
    rows = []
    for rank, rec in enumerate(recommendations, start=1):
        row = {
            "Rank": rank,
            "Title": rec.song.title,
            "Artist": rec.song.artist,
            "Genre": rec.song.genre,
            "Mood": rec.song.mood,
            "Energy": rec.song.energy,
            "Tempo (BPM)": rec.song.tempo_bpm,
            "Year": rec.song.release_year,
            "Total score": rec.total_score,
        }
        row.update({f"score_{k}": v for k, v in rec.criterion_scores.items()})
        rows.append(row)

    df = pd.DataFrame(rows)
    score_columns = [col for col in df.columns if col.startswith("score_")]
    column_order = [
        "Rank",
        "Title",
        "Artist",
        "Genre",
        "Mood",
        "Energy",
        "Tempo (BPM)",
        "Year",
        "Total score",
    ] + score_columns
    return df[column_order]


def main():
    st.set_page_config(page_title="Music Recommender", layout="wide")
    st.title("Music Recommendation Studio")
    st.markdown(
        "Use the form on the left to tell the system your preferred genre, mood, energy level, and era. "
        "Then generate ranked song recommendations with Gemini’s explanation for the top 3 picks."
    )

    api_key, env_path = load_environment()
    with st.sidebar.expander("Gemini API status", expanded=True):
        st.write("Loading `.env` file to check for GEMINI_API_KEY...")
        if api_key:
            st.success("GEMINI_API_KEY is loaded from the environment.")
            st.write("If you recently changed `.env`, restart Streamlit to reload it.")
        else:
            st.warning("GEMINI_API_KEY is not set.")
            if env_path.exists():
                st.write("`.env` was found, but GEMINI_API_KEY is missing or not loaded.")
            else:
                st.write("No `.env` file was found in the project root.")

    songs = load_catalog()
    profile = build_profile_form(songs)

    if st.sidebar.button("Generate ranked recommendations"):
        if not profile.preferred_genres:
            st.error("Please choose at least one genre before generating recommendations.")
            return

        try:
            result = recommend_with_justification(profile, songs, top_n=TOP_N, justification_top_k=3)
        except Exception as exc:
            st.warning(
                "Could not generate Gemini justification. Showing ranked results without generated explanation."
            )
            ranked_songs = rank_songs(profile, songs, top_n=TOP_N)
            result = RecommendationResult(
                ranked_songs=ranked_songs,
                justification=f"Gemini justification unavailable: {exc}",
            )

        st.subheader("Ranked recommendations")
        st.dataframe(recommendation_table(result.ranked_songs), use_container_width=True)

        st.subheader("Top 3 justification")
        st.write(result.justification)
    else:
        st.info("Configure your profile and click the button to generate recommendations.")


if __name__ == "__main__":
    main()
