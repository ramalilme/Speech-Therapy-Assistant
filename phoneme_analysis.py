"""
Dictionary-based phoneme comparison for recognized speech transcripts.

This module compares the dictionary pronunciation of the target word with
the dictionary pronunciation of the word recognized by Whisper.

IMPORTANT:
This is transcript-based phoneme comparison, not direct acoustic
pronunciation assessment.
"""

from nltk.corpus import cmudict


# --------------------------------------------------
# Load the pronunciation dictionary
# --------------------------------------------------

def load_dictionary():
    """Load the CMU Pronouncing Dictionary."""
    try:
        return cmudict.dict()
    except LookupError:
        return {}


dictionary = load_dictionary()


# --------------------------------------------------
# Retrieve phonemes for a word
# --------------------------------------------------

def get_phonemes(word):
    """
    Return the first dictionary pronunciation of a single word.

    Returns an empty list if the word is not found.
    """

    if not isinstance(word, str):
        return []

    word = word.strip().lower()

    # Remove common punctuation around the word.
    word = word.strip(".,!?;:\"'()[]{}")

    # Only compare individual alphabetic words.
    if not word or not word.isalpha():
        return []

    pronunciations = dictionary.get(word)

    if pronunciations:
        return list(pronunciations[0])

    return []


# --------------------------------------------------
# Compare phoneme sequences
# --------------------------------------------------

def compare_phonemes(target, spoken):
    """
    Compare target and recognized-word dictionary pronunciations.

    Uses edit-distance alignment to identify:
        - Substitutions
        - Deletions
        - Insertions

    Returns:
        target_phonemes
        spoken_phonemes
        mistakes
    """

    target_phonemes = get_phonemes(target)
    spoken_phonemes = get_phonemes(spoken)

    # Do not compare if either pronunciation is unavailable.
    if not target_phonemes or not spoken_phonemes:
        return (
            target_phonemes,
            spoken_phonemes,
            [],
        )

    target_length = len(target_phonemes)
    spoken_length = len(spoken_phonemes)

    # Create the edit-distance matrix.
    costs = [
        [0] * (spoken_length + 1)
        for _ in range(target_length + 1)
    ]

    # Initialize deletion costs.
    for i in range(1, target_length + 1):
        costs[i][0] = i

    # Initialize insertion costs.
    for j in range(1, spoken_length + 1):
        costs[0][j] = j

    # Calculate edit distances.
    for i in range(1, target_length + 1):
        for j in range(1, spoken_length + 1):

            if target_phonemes[i - 1] == spoken_phonemes[j - 1]:
                substitution_cost = 0
            else:
                substitution_cost = 1

            deletion_cost = costs[i - 1][j] + 1
            insertion_cost = costs[i][j - 1] + 1

            substitution_cost_total = (
                costs[i - 1][j - 1] + substitution_cost
            )

            costs[i][j] = min(
                deletion_cost,
                insertion_cost,
                substitution_cost_total,
            )

    # Backtrack to identify the differences.
    mistakes = []

    i = target_length
    j = spoken_length

    while i > 0 or j > 0:

        # Matching phonemes.
        if (
            i > 0
            and j > 0
            and target_phonemes[i - 1] == spoken_phonemes[j - 1]
            and costs[i][j] == costs[i - 1][j - 1]
        ):
            i -= 1
            j -= 1

        # Substitution.
        elif (
            i > 0
            and j > 0
            and costs[i][j] == costs[i - 1][j - 1] + 1
        ):
            mistakes.append({
                "operation": "substitution",
                "expected": target_phonemes[i - 1],
                "detected": spoken_phonemes[j - 1],
            })

            i -= 1
            j -= 1

        # Deletion: a target phoneme is absent from the recognized
        # word's dictionary pronunciation.
        elif (
            i > 0
            and costs[i][j] == costs[i - 1][j] + 1
        ):
            mistakes.append({
                "operation": "deletion",
                "expected": target_phonemes[i - 1],
                "detected": "MISSING",
            })

            i -= 1

        # Insertion: an additional phoneme occurs in the recognized
        # word's dictionary pronunciation.
        else:
            mistakes.append({
                "operation": "insertion",
                "expected": "NONE",
                "detected": spoken_phonemes[j - 1],
            })

            j -= 1

    # Restore the original sequence order.
    mistakes.reverse()

    return (
        target_phonemes,
        spoken_phonemes,
        mistakes,
    )


# --------------------------------------------------
# Generate feedback
# --------------------------------------------------

def generate_phoneme_feedback(mistakes):
    """
    Generate practice suggestions based on transcript-derived differences.

    These suggestions are not proof that a sound was mispronounced.
    """

    feedback = []

    for mistake in mistakes:

        operation = mistake.get("operation", "substitution")
        expected = mistake.get("expected", "NONE")
        detected = mistake.get("detected", "MISSING")

        if operation == "substitution":

            feedback.append(
                f"The recognized word's dictionary pronunciation "
                f"contains /{detected}/ where the target contains "
                f"/{expected}/. Practise the target word and compare "
                f"your recording with a reliable pronunciation model."
            )

        elif operation == "deletion":

            feedback.append(
                f"The target dictionary pronunciation includes "
                f"/{expected}/, which is absent from the recognized "
                f"word's dictionary pronunciation. Practise saying "
                f"the complete word slowly."
            )

        elif operation == "insertion":

            feedback.append(
                f"The recognized word's dictionary pronunciation "
                f"contains /{detected}/ without a corresponding "
                f"target phoneme. Check the transcript and recording; "
                f"this may be an ASR recognition difference."
            )

    return feedback