import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from scoring import calculate_score


def test_identical_words_return_100():
    assert calculate_score("Apple", "Apple") == 100.0


def test_scoring_is_case_insensitive():
    assert calculate_score("Apple", "apple") == 100.0


def test_partial_match_returns_lower_score():
    score = calculate_score("Apple", "Apples")

    assert 0 <= score < 100


def test_completely_different_words_return_lower_score():
    score = calculate_score("Apple", "Orange")

    assert 0 <= score < 100


def test_empty_target_returns_zero():
    assert calculate_score("", "Apple") == 0.0


def test_empty_recognized_text_returns_zero():
    assert calculate_score("Apple", "") == 0.0


def test_both_empty_strings_return_zero():
    assert calculate_score("", "") == 0.0


def test_unicode_script_mismatch_returns_zero():
    score = calculate_score("Banana", "बन्डाना")

    assert score == 0.0


def test_whitespace_does_not_change_score():
    assert calculate_score(" Apple ", "Apple") == 100.0


def test_punctuation_does_not_change_score():
    assert calculate_score("Apple!", "Apple") == 100.0