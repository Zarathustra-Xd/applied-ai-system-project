from __future__ import annotations

from typing import Iterable, List, Optional

from recommender.engine import Recommendation, RecommendationResult, UserProfile

FALLBACK_JUSTIFICATION = (
    "Gemini returned an unusable justification. The top song recommendations are still shown, "
    "but the short natural language explanation could not be trusted. "
    "Please verify your Gemini configuration or try again later."
)


def validate_profile(
    profile: UserProfile,
    allowed_genres: Optional[Iterable[str]] = None,
    allowed_moods: Optional[Iterable[str]] = None,
) -> List[str]:
    errors: List[str] = []

    if not profile.preferred_genres:
        errors.append("At least one preferred genre must be selected.")
    else:
        for genre in profile.preferred_genres:
            if not genre or not genre.strip():
                errors.append("Preferred genres must contain non-empty text.")
                break

    if not profile.preferred_mood or not profile.preferred_mood.strip():
        errors.append("Mood must be selected.")

    if profile.target_energy is None:
        errors.append("Energy level is required.")
    elif not (0.0 <= profile.target_energy <= 1.0):
        errors.append("Energy level must be between 0.0 and 1.0.")

    if not profile.era_preference or not profile.era_preference.strip():
        errors.append("Era preference must be provided.")

    if allowed_genres is not None:
        allowed = {genre.strip().lower() for genre in allowed_genres if genre and genre.strip()}
        for genre in profile.preferred_genres:
            if genre.strip().lower() not in allowed:
                errors.append(
                    f"Preferred genre '{genre}' is not available in the catalog."
                )

    if allowed_moods is not None and profile.preferred_mood.strip():
        allowed = {mood.strip().lower() for mood in allowed_moods if mood and mood.strip()}
        if profile.preferred_mood.strip().lower() not in allowed:
            errors.append(
                f"Mood '{profile.preferred_mood}' is not available in the catalog."
            )

    return errors


def sanitize_justification(
    raw_text: str,
    profile: UserProfile,
    top_recommendations: list[Recommendation],
) -> str:
    if not raw_text or not isinstance(raw_text, str):
        return FALLBACK_JUSTIFICATION

    sanitized = raw_text.strip()
    if len(sanitized) < 25:
        return FALLBACK_JUSTIFICATION

    lowered = sanitized.lower()
    important_terms = [profile.preferred_mood.lower()] + [g.lower() for g in profile.preferred_genres]
    relevant_hits = sum(1 for term in important_terms if term and term in lowered)

    song_hits = 0
    for rec in top_recommendations[:3]:
        title = rec.song.title.lower()
        artist = rec.song.artist.lower()
        if title in lowered or artist in lowered:
            song_hits += 1

    keyword_hits = sum(
        1
        for keyword in ["genre", "mood", "energy", "tempo", "era", "match", "recommend", "selected"]
        if keyword in lowered
    )

    if relevant_hits + song_hits + keyword_hits >= 2:
        return sanitized

    return FALLBACK_JUSTIFICATION


def check_top_genre_match(profile: UserProfile, recommendations: list[Recommendation]) -> Optional[str]:
    if not profile.preferred_genres or not recommendations:
        return None

    primary_genre = profile.preferred_genres[0].strip().lower()
    top_genre = recommendations[0].song.genre.strip().lower()

    if primary_genre and top_genre and primary_genre != top_genre:
        return (
            f"Warning: the top recommendation is '{recommendations[0].song.genre}', "
            f"which does not match the primary selected genre '{profile.preferred_genres[0]}'."
        )

    return None
