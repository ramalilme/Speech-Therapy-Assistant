from nltk.corpus import cmudict

dictionary = cmudict.dict()


def get_phonemes(word):

    word = word.lower()

    if word in dictionary:
        return dictionary[word][0]

    return []


def compare_phonemes(target, spoken):

    target_phonemes = get_phonemes(target)

    spoken_phonemes = get_phonemes(spoken)

    # If either word isn't found in the dictionary,
    # don't attempt comparison
    if not target_phonemes or not spoken_phonemes:

        return (
            target_phonemes,
            spoken_phonemes,
            []
        )

    mistakes = []

    max_len = min(
        len(target_phonemes),
        len(spoken_phonemes)
    )

    for i in range(max_len):

        if target_phonemes[i] != spoken_phonemes[i]:

            mistakes.append({
                "expected": target_phonemes[i],
                "detected": spoken_phonemes[i]
            })

    # Handle missing phonemes
    if len(target_phonemes) > len(spoken_phonemes):

        for sound in target_phonemes[max_len:]:

            mistakes.append({
                "expected": sound,
                "detected": "MISSING"
            })

    return (
        target_phonemes,
        spoken_phonemes,
        mistakes
    )


def generate_phoneme_feedback(mistakes):

    feedback = []

    for mistake in mistakes:

        expected = mistake["expected"]

        feedback.append(
            f"Practice the '{expected}' sound."
        )

    return feedback