"""ContentEngine: cutting a text into passages."""

from shotokai_connect.engines import content


def test_a_short_text_is_one_passage() -> None:
    assert content.passages("Der Mae-Geri ist ein gerader Fusstritt.") == [
        "Der Mae-Geri ist ein gerader Fusstritt."
    ]


def test_sentences_are_gathered_into_passages_of_readable_length() -> None:
    sentence = "Das Knie des Standbeins bleibt leicht gebeugt und die Ferse am Boden."
    text = " ".join([sentence] * 8)

    found = content.passages(text)

    assert len(found) > 1
    assert all(len(passage) <= content.PASSAGE_LENGTH for passage in found)
    assert " ".join(found) == text


def test_paragraphs_are_never_joined() -> None:
    assert content.passages("Erster Absatz.\n\nZweiter Absatz.") == [
        "Erster Absatz.",
        "Zweiter Absatz.",
    ]


def test_a_sentence_longer_than_a_passage_is_cut_at_a_word() -> None:
    text = "wort " * 100

    found = content.passages(text)

    assert all(len(passage) <= content.PASSAGE_LENGTH for passage in found)
    assert all(set(passage.split()) == {"wort"} for passage in found)


def test_nothing_gives_no_passages() -> None:
    assert content.passages("  \n\n ") == []
