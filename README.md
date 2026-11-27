# Study Flashcard Generation Service

A small local tool for turning lesson notes into reviewable flashcards. It uses Python's standard library only; no account, API key, or external service is needed.

## Run it

Use Python 3.9 or later:

```bash
python app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), load the sample lesson, and generate cards. Paste your own notes to try another lesson. Put `--- Page 2 ---` on a line by itself when the source page changes. Export approved cards as CSV.

Run the tests:

```bash
python -m unittest discover -s tests
```

## What it does

- Finds definition-style statements such as “Photosynthesis is …” and creates a question from the subject.
- Uses the exact source sentence as the answer. Each card includes the page number and evidence sentence.
- Rejects short or duplicate answers and reports statements it could not turn into cards. A teacher can manually approve a rejected card after review.
- Exposes `GET /api/sample` and `POST /api/generate` JSON endpoints. The generator is deterministic, so the same lesson produces the same cards.

## Decisions and limits

This prototype uses transparent rules instead of a text-generation API. That keeps it easy to run and avoids sending classroom material to a third party. Grounding is checked by matching each answer against the lesson text, and the answer is always the cited sentence. The trade-off is that it only generates cards for a small set of definition and fact patterns; it does not understand arbitrary prose. Rejected or unsupported material needs teacher review.

For an API-backed version, keep the same evidence requirement: retrieve a sentence from the lesson first, request a question and answer tied to that sentence, then reject outputs whose answer does not match the cited evidence. Log failed validation and require teacher approval for overrides.
