from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from recommender.engine import UserProfile, Recommendation, load_song_catalog, rank_songs

SONG_CSV_PATH = "data/songs.csv"
TOP_N = 3


@dataclass
class EvaluationCase:
    name: str
    profile: UserProfile
    expectation: str
    checker: Callable[[List[Recommendation]], Tuple[bool, Optional[str]]]


def top_genre_in_top_n(primary_genre: str, n: int = TOP_N) -> Callable[[List[Recommendation]], Tuple[bool, Optional[str]]]:
    def check(ranked: List[Recommendation]) -> Tuple[bool, Optional[str]]:
        primary = primary_genre.strip().lower()
        matches = [rec for rec in ranked[:n] if rec.song.genre.strip().lower() == primary]
        if matches:
            return True, None
        return False, f"Expected at least one '{primary_genre}' song in the top {n}, but found {[rec.song.genre for rec in ranked[:n]]}."

    return check


def era_match_in_top_n(era_pref: str, n: int = TOP_N) -> Callable[[List[Recommendation]], Tuple[bool, Optional[str]]]:
    def parse_era(value: str) -> Optional[Tuple[int, int]]:
        normalized = value.strip().lower()
        if not normalized:
            return None
        if normalized.endswith("s") and normalized[:-1].isdigit():
            start = int(normalized[:-1]) + (1900 if len(normalized[:-1]) == 2 else 0)
            return start, start + 9
        if "-" in normalized:
            parts = [p.strip() for p in normalized.split("-") if p.strip().isdigit()]
            if len(parts) == 2:
                return int(parts[0]), int(parts[1])
        if normalized.isdigit() and len(normalized) == 4:
            year = int(normalized)
            return year, year
        return None

    era_range = parse_era(era_pref)

    def check(ranked: List[Recommendation]) -> Tuple[bool, Optional[str]]:
        if era_range is None:
            return True, None
        low, high = era_range
        hits = [rec for rec in ranked[:n] if low <= rec.song.release_year <= high]
        if hits:
            return True, None
        return False, f"Expected at least one song released in {era_pref} in the top {n}, but found {[rec.song.release_year for rec in ranked[:n]]}."

    return check


def run_case(case: EvaluationCase, songs: List[Recommendation]) -> Tuple[bool, str]:
    ranked = rank_songs(case.profile, songs, top_n=TOP_N)
    passed, reason = case.checker(ranked)
    if passed:
        return True, "PASS"
    return False, reason or "Expectation not met."


def main() -> None:
    songs = load_song_catalog(SONG_CSV_PATH)
    cases: List[EvaluationCase] = [
        EvaluationCase(
            name="Low-energy jazz listener",
            profile=UserProfile(
                preferred_genres=["jazz"],
                preferred_mood="relaxed",
                target_energy=0.35,
                era_preference="any",
            ),
            expectation="A jazz song should appear in the top 3 recommendations.",
            checker=top_genre_in_top_n("jazz"),
        ),
        EvaluationCase(
            name="High-energy pop fan",
            profile=UserProfile(
                preferred_genres=["pop"],
                preferred_mood="happy",
                target_energy=0.90,
                era_preference="any",
            ),
            expectation="A pop song should appear in the top 3 recommendations.",
            checker=top_genre_in_top_n("pop"),
        ),
        EvaluationCase(
            name="Chill lofi listener",
            profile=UserProfile(
                preferred_genres=["lofi"],
                preferred_mood="chill",
                target_energy=0.40,
                era_preference="any",
            ),
            expectation="A lofi track should appear in the top 3 recommendations.",
            checker=top_genre_in_top_n("lofi"),
        ),
        EvaluationCase(
            name="Modern house enthusiast",
            profile=UserProfile(
                preferred_genres=["house"],
                preferred_mood="euphoric",
                target_energy=0.90,
                era_preference="2020-2024",
            ),
            expectation="A house song from the 2020-2024 era should appear in the top 3.",
            checker=era_match_in_top_n("2020-2024"),
        ),
        EvaluationCase(
            name="Aggressive metal listener",
            profile=UserProfile(
                preferred_genres=["metal"],
                preferred_mood="aggressive",
                target_energy=0.95,
                era_preference="any",
            ),
            expectation="A metal song should appear in the top 3 recommendations.",
            checker=top_genre_in_top_n("metal"),
        ),
        EvaluationCase(
            name="Reggae vibe seeker",
            profile=UserProfile(
                preferred_genres=["reggae"],
                preferred_mood="uplifting",
                target_energy=0.65,
                era_preference="any",
            ),
            expectation="A reggae song should appear in the top 3 recommendations.",
            checker=top_genre_in_top_n("reggae"),
        ),
    ]

    results: List[Tuple[str, bool, str, str]] = []
    for case in cases:
        passed, reason = run_case(case, songs)
        results.append((case.name, passed, case.expectation, reason))

    total = len(results)
    passed = sum(1 for _, ok, _, _ in results if ok)
    failed = total - passed

    print("Recommender Evaluation Summary")
    print("==============================")
    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print()

    for name, ok, expectation, reason in results:
        status = "PASS" if ok else "FAIL"
        print(f"{status}: {name}")
        print(f"  Expectation: {expectation}")
        if not ok:
            print(f"  Reason: {reason}")
        print()

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
