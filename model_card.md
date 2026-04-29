# Model Card: VibeFinder 1.0

---

## 1. Model Name

**VibeFinder 1.0**

---

## 2. Goal / Task

VibeFinder's goal is to predict which songs from a small catalog a user will enjoy, based on three inputs: their preferred genre, their preferred mood, and a target energy level on a 0–1 scale. It produces a ranked list of top 5 songs and explains the reason behind each pick in plain language.

This is a simplified version of **content-based filtering** — the same general idea behind Spotify's "Radio" feature, but without any listening history or collaborative data.

---

## 3. Algorithm Summary

VibeFinder scores every song in the catalog by comparing it to what the user said they like, then returns the songs with the highest scores.

Here is how the scoring works, explained without code:

- If a song's **genre** matches the user's favorite genre, it earns 2 points. Genre is the biggest signal because most people primarily sort their music taste by genre first.
- If a song's **mood** matches the user's preferred mood, it earns 1 point.
- For **energy**, the score is based on how *close* the song's energy is to the user's target — not whether it is simply high or low. A song that is exactly on target earns 1 full point; one that is completely opposite earns 0.
- For **positivity (valence)**, the same closeness rule applies but with a smaller maximum reward of 0.5 points.
- If the user prefers acoustic music and the song is highly acoustic, it earns a small bonus of 0.5 points.

After every song is scored, they are sorted from highest to lowest. The top 5 are returned as recommendations.

---

## 4. Reliability and Evaluation

This model is tested and improved through multiple reliability measures.

- **Automated tests**: `tests/test_recommender.py` checks core ranking functions and output formats. `reliability/eval.py` runs five profile-driven test cases and reports pass/fail status with failure reasons.
- **Confidence scoring**: Each recommendation includes a total score, and the gap between top-ranked songs serves as a proxy for confidence. Large score gaps indicate stronger confidence, while tight gaps signal uncertainty.
- **Logging and error handling**: The Streamlit app validates profiles and surfaces warnings for invalid genres or mood selections. The evaluation harness prints explicit failure reasons when expectations are not met.
- **Human evaluation**: I reviewed the output manually for edge cases such as high-energy blues and unknown-genre jazz-fusion to verify whether the recommendations felt plausible.

Summary:

- The system passed the main automated behavior checks for well-represented genres.
- It struggled when genre context was missing or rare, revealing cold-start and catalog imbalance issues.
- Confidence scores averaged around the top ranking gap heuristic rather than a calibrated probability, and that gap proved useful for flagging low-confidence recommendations.

---

## 5. Observed Behavior / Biases

**Filter bubble — genre dominance:**
The single biggest bias is that the 2-point genre bonus makes it nearly impossible for a non-matching genre to win, even if every other preference aligns perfectly. In the adversarial test (Profile 4), a user who said they wanted high-energy (0.9) blues got "Empty Crossroads" as their #1 result — a slow, quiet blues song with energy of 0.33. The genre+mood bonus was 3.0 points, which no energy-similar song could overcome (max energy score is 1.0). This means **genre always wins**, even when the user's strongest actual preference might be energy or mood.

**Single-song genres create a dead-end:**
For blues, metal, classical, country, R&B, EDM, and reggae users, the #1 result will always be the same single song for that genre, regardless of any other preferences. The system cannot offer variety to users of minority genres.

**Mood synonyms are invisible:**
"Chill" and "relaxed" score as a complete mismatch. A user who prefers "relaxed" music will never get credit for liking "Midnight Coding" (chill lofi), even though they are nearly the same vibe. This affects jazz, lofi, and ambient listeners most.

**The cold-start floor is very low:**
Profile 5 (unknown genre "jazz-fusion") showed that when genre never matches, the system degenerates into an energy-proximity ranking. The top results included lofi and country tracks that have nothing in common with jazz-fusion except similar energy levels.

---

## 6. Evaluation Process

Five user profiles were tested:

| Profile | Genre | Mood | Energy | Type |
|---|---|---|---|---|
| 1 — High-Energy Pop Fan | pop | happy | 0.9 | Normal |
| 2 — Chill Lofi Listener | lofi | chill | 0.35 | Normal |
| 3 — Deep Intense Rock | rock | intense | 0.95 | Normal |
| 4 — High-Energy Blues Melancholic | blues | melancholic | 0.9 | Adversarial |
| 5 — Unknown Genre Jazz-Fusion | jazz-fusion | relaxed | 0.5 | Edge case |

**What matched expectations:**
- Profiles 1, 2, and 3 all returned genre-matching songs at #1, with the correct mood and closest energy. The system behaved exactly as designed for well-represented genres.
- Profile 2 achieved the maximum possible score (4.50) for "Library Rain" — a perfect genre + mood + exact energy match.

**What was surprising:**
- Profile 4 (adversarial): "Empty Crossroads" ranked #1 despite its energy (0.33) being nearly the opposite of what the user asked for (0.9). The genre+mood dominance was stronger than expected — it overrode a 0.57-point energy deficit entirely.
- Profile 5 (edge case): The system returned reasonable-feeling fallbacks (#1 "Coffee Shop Stories" — jazz/relaxed) because the mood matched, but positions 2–5 were generic mid-energy tracks with no real jazz connection.

**Automated tests** in `tests/test_recommender.py` confirm that the pop/happy profile always returns the pop song first, and that `explain_recommendation` always returns a non-empty string.

---

## 7. Intended Use and Non-Intended Use

**Intended use:**
- Classroom exploration of how content-based filtering works.
- Learning how scoring weights encode assumptions about user taste.
- A starting point for experimenting with bias in simple recommendation algorithms.

**Not intended for:**
- Real user-facing music apps. The catalog is far too small and the scoring is too rigid.
- Any situation where personalization matters — the system has no memory of past interactions.
- Users whose genre preferences are not represented in the catalog (most non-Western genres).
- Making decisions about what music is "objectively better" — the scores only reflect similarity to one pre-defined profile, not artistic quality.

---

## 8. Ideas for Improvement

1. **Mood proximity graph**: Instead of binary match/no-match, group moods into clusters (e.g., chill/relaxed/peaceful = similar; intense/aggressive/energetic = similar). Award partial points for near-matches.
2. **Per-user genre weight**: Let the user tell the system whether genre, mood, or energy matters most to them. A user who picks music purely by energy should be able to set genre weight to 0.
3. **Diversity re-ranking**: After scoring, apply a penalty if the same genre or artist appears more than once in the top 5, so recommendations stay varied even when the catalog is small.

---

## 9. Personal Reflection

**Biggest learning moment:** Building the adversarial profile (high-energy blues melancholic) made it clear that no matter how careful the scoring logic seems, a bad weight choice can produce results that feel wrong to the user. The genre bonus was designed to prioritize the most reliable taste signal — but when the catalog has only one song for a genre, that "reliability" turns into a trap.

**How AI tools helped:** Using Claude to scaffold the scoring logic and the CSV expansion saved significant time. But I had to double-check the adversarial results manually — the AI output looked correct but the scoring math needed to be verified by tracing a specific song through the formula step by step to confirm the genre+mood dominance effect was real.

**What surprised me about simple algorithms:** Even with just four scoring rules and 18 songs, the system produces results that *feel* like real recommendations for well-represented profiles. Profile 1 and Profile 2 both returned results that a human music fan would recognize as sensible. The surprise is how quickly that illusion breaks — Profile 4 exposes the brittleness immediately.

**What I would try next:** I would add a "mood distance" function that scores partial matches between similar moods, and experiment with lowering the genre weight from 2.0 to 1.5 to see if the adversarial profile improves without hurting the normal profiles. I would also try adding a fifth test profile — a user with perfectly average preferences across all features (genre: pop, mood: happy, energy: 0.5, valence: 0.5) — to see which songs float to the top when no strong signal dominates.

---

## 10. Reflection and Ethics: AI Collaboration, Biases, and Testing Results

### What are the limitations or biases in your system?

The primary bias is genre dominance. The 2.0-point genre bonus strongly favors songs that match the requested genre, even when the user’s energy or mood preference is very different. This can produce recommendations that are genre-correct but experience-wrong, especially for niche or rare genres.

The system also suffers from catalog imbalance: genres with only one song create a dead-end, and users in those genres have no meaningful choice. Synonym blindness is another limitation: similar moods like "chill" and "relaxed" are treated as completely distinct, which reduces the model’s ability to generalize.

### Could your AI be misused, and how would you prevent that?

This music demo is low-risk, but the same architecture could be problematic if repurposed for sensitive domains like hiring, lending, or healthcare recommendations. In those contexts, fixed weight rules and sparse data can amplify unfairness.

Prevention would require explicit documentation of feature weights, stronger fairness checks, and human-in-the-loop review. I would also add confidence thresholds and fallback behavior when the model is uncertain, rather than presenting weak matches as strong recommendations.

### What surprised you while testing your AI's reliability?

I was surprised by how clearly the adversarial profile exposed a reliability failure. The system confidently recommended a low-energy blues song for a high-energy blues profile, which showed that the model was not just wrong but wrong with high confidence.

I was also surprised that a simple confidence signal — the score gap between top recommendations — was useful. Tight score gaps revealed cases where the model was guessing, which is an important signal that can be surfaced to users.

### Describe your collaboration with AI during this project

I used AI as a project partner for structure and refinement. A helpful suggestion was to separate the project into a modular engine, guardrails, and evaluation harness. That improved maintainability and made the logic easier to test.

A flawed suggestion was when the AI recommended a Gemini justification integration path that did not match the installed `google.genai` package API. That led to an unsupported implementation attempt and ultimately to removing the justification feature and focusing on the ranking engine.

### Summary of testing results

- The system passed core behavior checks for normal profiles (pop/happy, lofi/chill, rock/intense).
- It failed or became unreliable for rare or unsupported genres (blues high-energy and jazz-fusion), exposing strong bias and cold-start issues.
- Automated tests in `tests/test_recommender.py` validated basic ranking and output generation, but manual edge-case evaluation was necessary to understand the system's real reliability.
