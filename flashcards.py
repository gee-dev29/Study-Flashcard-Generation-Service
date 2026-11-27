import re
from difflib import SequenceMatcher


PAGE_MARKER = re.compile(r"^\s*(?:---\s*Page\s+(\d+)\s*---|\[Page\s+(\d+)\])\s*$", re.I)
SENTENCE = re.compile(r"[^.!?]+[.!?]?")
FACT = re.compile(
    r"^(?P<subject>[\w][^,;.!?]*?)\s+"
    r"(?P<relation>is|are|means|refers to|contains|includes|produces|"
    r"causes|uses|needs|requires|consists of)\s+"
    r"(?P<rest>[^.!?]+)[.!?]?$",
    re.I,
)

QUESTION_FORMS = {
    "is": "What is {subject}?",
    "are": "What are {subject}?",
    "means": "What does {subject} mean?",
    "refers to": "What does {subject} refer to?",
    "contains": "What does {subject} contain?",
    "includes": "What does {subject} include?",
    "produces": "What does {subject} produce?",
    "causes": "What does {subject} cause?",
    "uses": "What does {subject} use?",
    "needs": "What does {subject} need?",
    "requires": "What does {subject} require?",
    "consists of": "What does {subject} consist of?",
}


def _lesson_sentences(lesson):
    page = 1
    content = []
    for line in lesson.splitlines():
        marker = PAGE_MARKER.match(line)
        if marker:
            if content:
                yield from ((page, sentence.strip()) for sentence in SENTENCE.findall(" ".join(content)) if sentence.strip())
                content.clear()
            page = int(marker.group(1) or marker.group(2))
        else:
            content.append(line)
    if content:
        yield from ((page, sentence.strip()) for sentence in SENTENCE.findall(" ".join(content)) if sentence.strip())


def _question_for(sentence):
    match = FACT.match(sentence)
    if not match:
        return None
    subject = match.group("subject").strip()
    if not subject or len(subject.split()) > 6:
        return None
    relation = match.group("relation").lower()
    if not subject.isupper() and not (len(subject) > 1 and subject[1].isupper()):
        subject = subject[0].lower() + subject[1:]
    return QUESTION_FORMS[relation].format(subject=subject)


def _key(value):
    return re.sub(r"\W+", " ", value.casefold()).strip()


def generate_cards(lesson):
    accepted = []
    rejected = []
    questions = []
    seen_answers = set()
    sentence_count = 0

    for page, sentence in _lesson_sentences(lesson):
        question = _question_for(sentence)
        if question is None:
            continue
        sentence_count += 1
        card = {
            "question": question,
            "answer": sentence,
            "source_page": page,
            "evidence": sentence,
            "status": "accepted",
        }
        reason = None
        answer_key = _key(sentence)
        question_key = _key(question)

        if len(sentence.split()) < 7 or len(sentence.split()) > 60:
            reason = "Answer is outside the length limit."
        elif answer_key not in _key(lesson):
            reason = "Answer could not be matched to the lesson."
        elif answer_key in seen_answers or any(
            SequenceMatcher(None, question_key, previous).ratio() >= 0.88
            for previous in questions
        ):
            reason = "This card is too similar to one already included."

        if reason:
            card["status"] = "rejected"
            card["reason"] = reason
            rejected.append(card)
        else:
            accepted.append(card)
            questions.append(question_key)
            seen_answers.add(answer_key)

    return {
        "cards": accepted,
        "rejected": rejected,
        "stats": {
            "accepted": len(accepted),
            "rejected": len(rejected),
            "skipped": max(0, sum(1 for _ in _lesson_sentences(lesson)) - sentence_count),
        },
    }
