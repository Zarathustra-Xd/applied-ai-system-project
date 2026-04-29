# Music Recommender Simulation

## Project Summary

The original project from Modules 1–3 is called **Music Recommender Simulation**. Its goal was to demonstrate how a music recommendation system can use structured song features and a user taste profile to generate ranked suggestions, explain those choices, and support reliability checks.

In this repository, the system now includes a Streamlit user interface, a rule-based recommendation engine, and reliability tooling that validates profile input and tests ranking output.

---

## Title and Summary

**Music Recommender Simulation** is a compact AI-style recommendation system that scores songs against a listener profile and returns the best matches. It matters because it shows how personalized recommendation logic can be built transparently with explainable rules, rather than depending on opaque machine learning models.

This project is useful as a portfolio example of how to design, implement, and evaluate a recommender with clear engineering discipline.

---

## Architecture Overview

The system is composed of three main components:

- `app.py`: Streamlit frontend for interactive profile creation and ranked recommendation display.
- `recommender/engine.py`: Core ranking engine that loads the song catalog, scores each song, and returns the top matches.
- `reliability/`: Validation and evaluation tools that check profile quality and verify expected recommendation behavior.

### System Diagram

```mermaid
flowchart LR
    User[User / Human] --> UI[Streamlit UI / CLI]
    UI --> Profile[UserProfile builder]
    Songs[Song catalog (data/songs.csv)] --> Engine[Recommender engine]
    Profile --> Engine
    Engine --> Ranked[Ranked recommendations]
    Ranked --> Output[Streamlit table / CLI output]
    Ranked --> Guardrails[Guardrails & validation]
    Guardrails --> Output
    Evaluator[Evaluation harness] --> Engine
    Human --> Evaluator
```

---

## Setup Instructions

1. Clone the repository:

```bash
git clone <repository-url>
cd applied-ai-system-final
```

2. Create and activate a Python virtual environment:

```bash
python -m venv myvenv
myvenv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the Streamlit app:

```bash
streamlit run app.py
```

5. Run the CLI recommender:

```bash
python src/main.py
```

6. Run the evaluation harness:

```bash
python reliability/eval.py
```

---

## Sample Interactions

### Example 1 — High-energy pop listener

- Input: preferred genres `['pop']`, mood `happy`, energy `0.9`, era `any`
- Output: the top recommendations are high-energy pop songs with matching mood, and the UI shows the ranked table with score components.

### Example 2 — Chill lofi listener

- Input: preferred genres `['lofi']`, mood `chill`, energy `0.35`, era `any`
- Output: the top recommendations include lofi and ambient tracks that fit a relaxed, low-energy profile.

### Example 3 — Evaluation case

- Input: a `UserProfile` for a reggae listener with `target_energy=0.65`
- Output: `reliability/eval.py` confirms at least one reggae song appears in the top 3 and prints `PASS` or `FAIL`.

## Visual Walkthrough

The `assets/` folder now includes a complete end-to-end screenshot walkthrough.

### Architecture overview
- `assets/systemDiagram.png` — architecture overview of the UI, recommendation engine, and evaluation harness.

### Streamlit app walkthrough
- `assets/Streamlit3.png` — user profile input screen with genre, mood, energy, and era controls.
- `assets/Streamlit1.png` — main dashboard view after the app loads.
- `assets/Streamlit4.png` — recommendation results table showing ranked songs and score components.
- `assets/Streamlit5.png` — final results view with the completed ranked recommendation output.

### CLI output screenshots from `src/main.py`
- `assets/1.png` — output for profile 1 / command-line run showing the first example recommendation table.
![output for profile 1](assets/1.png)
- `assets/2.png` — output for profile 2 / command-line run showing the second example recommendation table.
![output for profile 2](assets/2.png)
- `assets/3.png` — output for profile 3 / command-line run showing the third example recommendation table.
![output for profile 3](assets/3.png)
- `assets/4.png` — output for profile 4 / command-line run showing the adversarial blues example.
![output for profile 4](assets/4.png)
- `assets/5.png` — output for profile 5 / command-line run showing the edge-case jazz-fusion example.
![output for profile 5](assets/5.png)


## System Architecture
![Architecture diagram](assets/systemDiagram.png)

## Streamlit app
![Streamlit input screen](assets/Streamlit3.png)

![Streamlit dashboard](assets/Streamlit1.png)

## Recommendation results
![Recommendation results](assets/Streamlit4.png)

## Final results view
![Final results view](assets/Streamlit5.png)

### Evaluation and testing outputs
- `assets/eval.png` — evaluation harness output showing pass/fail results.
- `assets/test.png` — test run screenshot confirming automated validation.

## Evaluation output
![Evaluation harness output](assets/eval.png)

## Test output
![Automated test output](assets/test.png)

---

## Design Decisions

- **Explainable ranking**: I chose a rule-based scoring model so the recommendation logic is transparent and easy to inspect.
- **Genre and mood weighting**: Genre and mood receive the highest weight because they are the strongest signals in this small catalog.
- **Modular architecture**: Separating `engine`, `guardrails`, and `eval` keeps the project maintainable and makes each responsibility clear.
- **UI plus reliability**: Combining a Streamlit interface with automated evaluation demonstrates both user experience and engineering rigor.

### Trade-offs

- The system uses a small catalog and fixed scoring rules, which makes it easy to understand but limits personalization compared to large-scale collaborative systems.
- It prioritizes transparency over accuracy, so it is best suited as a demonstrative portfolio project rather than a production recommender.

---

## Testing Summary

- **Automated tests**: `reliability/eval.py` runs six evaluation cases and verifies that expected genre or era matches appear in the top 3.
- **Validation checks**: `reliability/guardrails.py` validates the user profile and emits warnings when profile inputs are invalid or inconsistent.
- **What worked**: The engine reliably surfaced songs that matched the requested genre and mood for the tested profiles.
- **What didn’t**: The system struggles when the preferred genre is rare in the catalog, exposing a bias toward genres with more representation.
- **What I learned**: Reliable AI requires both user-facing validation and targeted tests to prove that the behavior matches product expectations.

---

## Reflection

This project taught me that good AI design is as much about structure and responsibility as it is about prediction. A clear scoring function and a small catalog made it easier to reason about recommendations, but they also revealed how important weight choices are for user experience.

### Insights

- The choice of score weights encodes product priorities: genre and mood dominance makes the app feel genre-consistent, while energy and era adjust nuance.
- Small datasets can create unfair outcomes if one genre or mood is underrepresented.
- Testing with edge cases is essential; it exposed when the system returned a same-genre song despite a mismatched energy target.

### Why this matters for employers

This README shows I can turn a concept from Modules 1–3 into a working, explainable system with user-facing UI, evaluation tooling, and a responsible engineering mindset.




