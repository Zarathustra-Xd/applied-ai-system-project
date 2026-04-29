from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from google import genai

from recommender.gemini_client import DEFAULT_MODEL_NAME, get_gemini_client


@dataclass
class UserProfile:
    preferred_genres: List[str]
    preferred_mood: str
    target_energy: float
    era_preference: str
    preferred_tempo_range: Optional[Tuple[int, int]] = None


@dataclass
class SongRecord:
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: int
    valence: float
    danceability: float
    acousticness: float
    release_year: int
    description: str


@dataclass
class Recommendation:
    song: SongRecord
    total_score: float
    criterion_scores: Dict[str, float]
    reasons: List[str]


@dataclass
class RecommendationResult:
    ranked_songs: List[Recommendation]
    justification: str


def _normalize_text(value: str) -> str:
    return value.strip().lower()


def _parse_era_preference(era_preference: str) -> Optional[Tuple[int, int]]:
    era = _normalize_text(era_preference)
    if not era or era in {"any", "all", "whatever", "none"}:
        return None

    if "modern" in era or "new" in era or "current" in era:
        return 2018, 9999

    if "classic" in era or "vintage" in era or "pre-2000" in era or "old" in era:
        return 0, 1999

    if era.endswith("s"):
        prefix = era[:-1]
        if prefix.isdigit():
            decade = int(prefix)
            if len(prefix) == 2:
                decade += 1900
            return decade, decade + 9

    if "-" in era:
        parts = [part.strip() for part in era.split("-") if part.strip()]
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            return int(parts[0]), int(parts[1])

    if era.isdigit() and len(era) == 4:
        year = int(era)
        return year, year

    return None


def _tempo_score(tempo: int, tempo_range: Tuple[int, int]) -> float:
    low, high = tempo_range
    if low <= tempo <= high:
        return 1.5

    distance = min(abs(tempo - low), abs(tempo - high))
    score = max(0.0, 1.5 - distance / 40.0)
    return round(score, 2)


def _era_score(release_year: int, era_range: Optional[Tuple[int, int]]) -> float:
    if era_range is None:
        return 0.5

    low, high = era_range
    if low <= release_year <= high:
        return 1.5

    distance = min(abs(release_year - low), abs(release_year - high))
    score = max(0.0, 1.5 - distance / 15.0)
    return round(score, 2)


def _energy_score(song_energy: float, target_energy: float) -> float:
    score = max(0.0, 2.0 - abs(song_energy - target_energy) * 2.0)
    return round(score, 2)


def _default_tempo_range_for_energy(target_energy: float) -> Tuple[int, int]:
    center = int(60 + target_energy * 120)
    return max(40, center - 20), min(220, center + 20)


def load_song_catalog(csv_path: str | Path) -> List[SongRecord]:
    songs: List[SongRecord] = []
    with open(csv_path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            songs.append(
                SongRecord(
                    id=int(row["id"]),
                    title=row["title"],
                    artist=row["artist"],
                    genre=row["genre"],
                    mood=row["mood"],
                    energy=float(row["energy"]),
                    tempo_bpm=int(float(row["tempo_bpm"])),
                    valence=float(row["valence"]),
                    danceability=float(row["danceability"]),
                    acousticness=float(row["acousticness"]),
                    release_year=int(row.get("release_year", 0) or 0),
                    description=row.get("description", ""),
                )
            )
    return songs


def score_song(profile: UserProfile, song: SongRecord) -> Recommendation:
    preferred_genres = {g.strip().lower() for g in profile.preferred_genres}
    normalized_genre = _normalize_text(song.genre)
    normalized_mood = _normalize_text(song.mood)
    target_mood = _normalize_text(profile.preferred_mood)

    criterion_scores: Dict[str, float] = {}
    reasons: List[str] = []

    genre_score = 3.0 if normalized_genre in preferred_genres else 0.0
    criterion_scores["genre"] = genre_score
    if genre_score:
        reasons.append("genre match (+3.0)")

    mood_score = 2.0 if normalized_mood == target_mood else 0.0
    criterion_scores["mood"] = mood_score
    if mood_score:
        reasons.append("mood match (+2.0)")

    energy_score = _energy_score(song.energy, profile.target_energy)
    criterion_scores["energy"] = energy_score
    reasons.append(f"energy similarity (+{energy_score:.2f})")

    tempo_range = profile.preferred_tempo_range or _default_tempo_range_for_energy(profile.target_energy)
    bpm_score = _tempo_score(song.tempo_bpm, tempo_range)
    criterion_scores["bpm_range"] = bpm_score
    if bpm_score >= 1.0:
        reasons.append(f"tempo in preferred range ({tempo_range[0]}-{tempo_range[1]} BPM) (+{bpm_score:.2f})")
    else:
        reasons.append(f"tempo distance from preferred range (+{bpm_score:.2f})")

    era_range = _parse_era_preference(profile.era_preference)
    era_score_value = _era_score(song.release_year, era_range)
    criterion_scores["era"] = era_score_value
    if era_range is not None:
        reasons.append(
            f"era match with preference '{profile.era_preference}' (+{era_score_value:.2f})"
        )
    else:
        reasons.append(f"era preference fallback (+{era_score_value:.2f})")

    total_score = round(sum(criterion_scores.values()), 2)
    return Recommendation(song=song, total_score=total_score, criterion_scores=criterion_scores, reasons=reasons)


def rank_songs(profile: UserProfile, songs: List[SongRecord], top_n: int = 10) -> List[Recommendation]:
    ranked = sorted(
        (score_song(profile, song) for song in songs),
        key=lambda rec: rec.total_score,
        reverse=True,
    )
    return ranked[:top_n]


def _create_justification_prompt(profile: UserProfile, top_recommendations: List[Recommendation], max_entries: int = 3) -> str:
    summary_lines = [
        f"User profile: genres={profile.preferred_genres}, mood={profile.preferred_mood},"
        f" energy={profile.target_energy}, era={profile.era_preference},"
        f" tempo_range={profile.preferred_tempo_range or 'derived from energy'}.",
        "Explain why the top picks are a good match in a short, natural language justification.",
    ]

    for rank, recommendation in enumerate(top_recommendations[:max_entries], start=1):
        song = recommendation.song
        summary_lines.append(
            f"{rank}. {song.title} by {song.artist} — genre={song.genre}, mood={song.mood},"
            f" tempo={song.tempo_bpm} BPM, year={song.release_year}."
            f" Reasons: {', '.join(recommendation.reasons)}."
        )

    summary_lines.append(
        "Write a concise paragraph describing why these songs were selected and how they match the profile."
    )
    return "\n".join(summary_lines)


def _ensure_gemini_client():
    get_gemini_client()
    return genai.Client()


def generate_top_picks_justification(
    profile: UserProfile,
    ranked_songs: List[Recommendation],
    top_k: int = 3,
) -> str:
    if not ranked_songs:
        return "No recommendations were available to generate a justification."

    prompt = _create_justification_prompt(profile, ranked_songs, max_entries=top_k)
    try:
        client = _ensure_gemini_client()
        response = client.models.generate_content(
            model=DEFAULT_MODEL_NAME,
            contents=prompt,
        )
        return response.text.strip() if getattr(response, "text", None) else "No justification returned."
    except Exception as error:
        fallback = (
            "Gemini justification is unavailable. "
            "The ranked recommendations are still shown, but the short natural language justification could not be generated."
        )
        if "GEMINI_API_KEY" in str(error) or "api_key" in str(error).lower():
            fallback += " Set GEMINI_API_KEY in your environment or .env file to enable Gemini justification."
        return f"{fallback} ({error})"


def recommend_with_justification(
    profile: UserProfile,
    songs: List[SongRecord],
    top_n: int = 10,
    justification_top_k: int = 3,
) -> RecommendationResult:
    ranked_songs = rank_songs(profile, songs, top_n=top_n)
    justification = generate_top_picks_justification(profile, ranked_songs, top_k=justification_top_k)
    return RecommendationResult(ranked_songs=ranked_songs, justification=justification)


__all__ = [
    "UserProfile",
    "SongRecord",
    "Recommendation",
    "RecommendationResult",
    "load_song_catalog",
    "score_song",
    "rank_songs",
    "generate_top_picks_justification",
    "recommend_with_justification",
]
