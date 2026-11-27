import unittest

from flashcards import generate_cards


class GenerateCardsTests(unittest.TestCase):
    def test_answers_quote_lesson_and_keep_page_reference(self):
        lesson = (
            "--- Page 3 ---\n"
            "Photosynthesis is the process plants use to turn light into stored energy."
        )
        result = generate_cards(lesson)

        self.assertEqual(len(result["cards"]), 1)
        card = result["cards"][0]
        self.assertEqual(card["question"], "What is photosynthesis?")
        self.assertEqual(card["answer"], lesson.splitlines()[1])
        self.assertEqual(card["evidence"], card["answer"])
        self.assertEqual(card["source_page"], 3)

    def test_repeated_facts_are_rejected_as_duplicates(self):
        sentence = "Photosynthesis is the process plants use to turn light into stored energy."
        result = generate_cards(f"{sentence} {sentence}")

        self.assertEqual(len(result["cards"]), 1)
        self.assertEqual(len(result["rejected"]), 1)
        self.assertIn("similar", result["rejected"][0]["reason"])

    def test_short_answer_is_rejected(self):
        result = generate_cards("Mitosis is cell division.")

        self.assertEqual(result["cards"], [])
        self.assertEqual(result["rejected"][0]["status"], "rejected")
        self.assertEqual(result["stats"]["rejected"], 1)

    def test_acronym_subject_keeps_its_capitalization(self):
        result = generate_cards("DNA is the molecule that carries genetic information.")

        self.assertEqual(result["cards"][0]["question"], "What is DNA?")

    def test_other_sentences_are_skipped(self):
        result = generate_cards("Cells contain a nucleus. Some cells divide quickly.")

        self.assertEqual(result["cards"], [])
        self.assertEqual(result["rejected"], [])
        self.assertEqual(result["stats"]["skipped"], 2)


if __name__ == "__main__":
    unittest.main()
