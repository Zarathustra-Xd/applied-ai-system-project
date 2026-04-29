from pathlib import Path

from recommender.engine import UserProfile, SongRecord, load_song_catalog, rank_songs, score_song


def test_load_song_catalog_reads_csv_file():
    path = Path(__file__).parent.parent / "data" / "songs.csv"
    songs = load_song_catalog(path)

    assert len(songs) > 0
    assert isinstance(songs[0], SongRecord)
    assert songs[0].title != ""


def test_score_song_returns_scores_for_each_criterion():
    song = SongRecord(
        id=101,
        title="Test Pick",
        artist="Demo Artist",
        genre="pop",
        mood="happy",
        energy=0.82,
        tempo_bpm=118,
        valence=0.9,
        danceability=0.8,
        acousticness=0.1,
        release_year=2022,
        description="A bright test track.",
    )
    profile = UserProfile(
        preferred_genres=["pop"],
        preferred_mood="happy",
        target_energy=0.8,
        era_preference="2020s",
        preferred_tempo_range=(110, 130),
    )

    recommendation = score_song(profile, song)

    assert recommendation.total_score > 0
    assert recommendation.criterion_scores["genre"] == 3.0
    assert recommendation.criterion_scores["mood"] == 2.0
    assert "genre match" in recommendation.reasons[0]


def test_rank_songs_prefers_matching_songs():
    songs = [
        SongRecord(
            id=1,
            title="Happy Pop",
            artist="A",
            genre="pop",
            mood="happy",
            energy=0.8,
            tempo_bpm=120,
            valence=0.8,
            danceability=0.7,
            acousticness=0.2,
            release_year=2022,
            description="",
        ),
        SongRecord(
            id=2,
            title="Chill Lofi",
            artist="B",
            genre="lofi",
            mood="chill",
            energy=0.4,
            tempo_bpm=80,
            valence=0.6,
            danceability=0.5,
            acousticness=0.9,
            release_year=2021,
            description="",
        ),
    ]
    profile = UserProfile(
        preferred_genres=["pop"],
        preferred_mood="happy",
        target_energy=0.8,
        era_preference="2020s",
        preferred_tempo_range=(100, 130),
    )

    ranked = rank_songs(profile, songs, top_n=2)

    assert len(ranked) == 2
    assert ranked[0].song.title == "Happy Pop"
    assert ranked[0].total_score >= ranked[1].total_score
