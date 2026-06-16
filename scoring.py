import Levenshtein

def calculate_score(target, spoken):

    distance = Levenshtein.distance(
        target.strip().lower(),
        spoken.strip().lower()
    )

    score = (
        1 -
        distance /
        max(
            len(target.strip()),
            len(spoken.strip())
        )
    ) * 100

    return round(score, 2)