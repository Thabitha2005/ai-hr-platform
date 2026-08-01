import re

FILLER_WORDS = ["um", "uh", "like", "you know", "sort of", "kind of", "basically", "actually"]


def score_communication(turns: list[dict]) -> dict:
    """Scores communication quality from transcript text (no audio required
    in this text-first version; when voice/STT is added, pass acoustic
    features like pace and pause length in alongside the transcript).

    turns: [{"question": str, "answer": str}, ...]
    """
    all_answers = " ".join(t["answer"] for t in turns if t.get("answer"))
    if not all_answers.strip():
        return {"score": 0.0, "breakdown": {"reason": "No answers recorded"}}

    words = re.findall(r"\b\w+\b", all_answers.lower())
    word_count = len(words)

    filler_count = sum(all_answers.lower().count(f) for f in FILLER_WORDS)
    filler_ratio = filler_count / max(word_count, 1)

    sentences = re.split(r"[.!?]+", all_answers)
    sentences = [s.strip() for s in sentences if s.strip()]
    avg_sentence_len = word_count / max(len(sentences), 1)

    vocab_richness = len(set(words)) / max(word_count, 1)

    avg_answer_len = word_count / max(len(turns), 1)
    completeness_score = min(100, (avg_answer_len / 40) * 100)  # ~40 words = solid answer

    filler_score = max(0, 100 - (filler_ratio * 1000))
    clarity_score = 100 if 8 <= avg_sentence_len <= 25 else max(0, 100 - abs(avg_sentence_len - 16) * 4)
    vocab_score = min(100, vocab_richness * 200)

    overall = round(
        completeness_score * 0.35 + filler_score * 0.25 + clarity_score * 0.25 + vocab_score * 0.15,
        1,
    )

    return {
        "score": overall,
        "breakdown": {
            "completeness_score": round(completeness_score, 1),
            "filler_word_score": round(filler_score, 1),
            "clarity_score": round(clarity_score, 1),
            "vocabulary_score": round(vocab_score, 1),
            "filler_words_detected": filler_count,
            "avg_answer_length_words": round(avg_answer_len, 1),
        },
    }
