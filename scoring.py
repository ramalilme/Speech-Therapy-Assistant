import string
import unicodedata

import Levenshtein


def calculate_score(target, spoken):
    def normalize(text):
        text = unicodedata.normalize("NFKC", text).casefold().strip()
        text = text.translate(str.maketrans("", "", string.punctuation))
        return " ".join(text.split())

    target_normalized = normalize(target)
    spoken_normalized = normalize(spoken)

    if not target_normalized or not spoken_normalized:
        return 0.0

    target_letters = [char for char in target_normalized if char.isalpha()]
    spoken_letters = [char for char in spoken_normalized if char.isalpha()]

    target_has_latin = any(
        "LATIN" in unicodedata.name(char, "") for char in target_letters
    )
    spoken_has_latin = any(
        "LATIN" in unicodedata.name(char, "") for char in spoken_letters
    )
    target_has_non_latin = any(
        "LATIN" not in unicodedata.name(char, "") for char in target_letters
    )
    spoken_has_non_latin = any(
        "LATIN" not in unicodedata.name(char, "") for char in spoken_letters
    )

    if (target_has_latin and spoken_has_non_latin) or (
        spoken_has_latin and target_has_non_latin
    ):
        return 0.0

    max_length = max(len(target_normalized), len(spoken_normalized))
    distance = Levenshtein.distance(target_normalized, spoken_normalized)
    score = (1 - distance / max_length) * 100

    return round(max(0.0, score), 2)
