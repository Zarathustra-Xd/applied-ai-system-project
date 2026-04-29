# Reflection and Ethics

## What are the limitations or biases in your system?

This recommender uses a small, hand-crafted song catalog and a rule-based scoring model. The most obvious bias is that genre matching is too powerful: a song with the right genre can beat songs with much better energy or mood alignment because genre earns the largest point bonus. That means users can receive recommendations that feel genre-correct but experience-incorrect.

Another bias is catalog imbalance. Genres with more songs are more likely to appear in top recommendations, while rare genres are underrepresented. If a user picks a genre with few catalog entries, the system often returns the only available match regardless of whether the song truly fits the requested energy or mood.

The system also uses exact text matching for genres and moods, so synonyms or minor typos are treated as mismatches. This makes the model brittle and less inclusive of natural user language.

## Could your AI be misused, and how would you prevent that?

This specific app is low-risk as a music recommendation demo. However, the same rule-based design could be misused if applied to more sensitive domains, such as job candidate matching, housing recommendations, or loan approvals, where biased attribute weighting can amplify unfairness.

To prevent misuse, I would add these safeguards:

- Explicitly document how each feature is weighted and why.
- Collect and audit catalog coverage to ensure no group is systematically underrepresented.
- Add fallback behavior when the model confidence is low (e.g., when top scores are too close or a requested genre is absent).
- Avoid applying this exact architecture to sensitive applications without stronger fairness checks, user feedback loops, and human review.

## What surprised you while testing your AI's reliability?

The most surprising finding was how quickly the system broke when a requested genre existed only once in the catalog. In the adversarial blues test, the model still recommended a low-energy blues song for a high-energy blues listener because the genre/mood match outweighed the energy mismatch. That exposed a real reliability issue: the system can be confidently wrong when the catalog is sparse.

I was also surprised by how useful simple confidence signals were. When the score difference between the top recommendations was small, the model was effectively guessing. That insight led me to think about adding a “not confident” warning for users instead of presenting the result as a strong recommendation.

## Collaboration with AI during this project

I used AI assistance throughout the project as a development partner and editor. One helpful suggestion was when the AI recommended structuring the project into separate modules for the engine, guardrails, and evaluation harness. That advice improved readability and made the system easier to test.

A flawed suggestion occurred during the integration of Gemini-based justification: the AI proposed a model and API usage that did not match the installed `google.genai` package version. That led to an unsupported implementation path, so I removed the Gemini justification feature and refocused on the core ranking engine.

## Final thoughts

This project showed that responsible AI is not just about getting a working output. It is about understanding where the model is confident, where it is biased, and how to make its limitations visible. Simple systems can still be useful if they are transparent and if they surface their own uncertainty.
