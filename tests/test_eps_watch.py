import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from eps_watch import extract_eps, judge  # noqa: E402


def test_extract_adjusted_eps():
    eps, _ = extract_eps("Non-GAAP diluted EPS was $3.42, up 12% year over year.")
    assert eps == 3.42


def test_strictly_greater_is_yes():
    assert judge("Adjusted EPS of $1.95", 1.93).result == "YES"


def test_equal_is_no():
    # The whole point: equal to the threshold settles NO, not YES.
    assert judge("Adjusted EPS of $1.93", 1.93).result == "NO"


def test_beats_consensus_but_below_threshold_is_no():
    # Consensus 1.89, threshold 1.93, print 1.91: a "beat" that settles NO.
    assert judge("Non-GAAP EPS was $1.91", 1.93).result == "NO"


def test_missing_number_is_unknown_never_guessed():
    v = judge("Revenue grew strongly this quarter.", 1.93)
    assert v.result == "UNKNOWN" and v.eps is None


def test_negative_eps():
    eps, _ = extract_eps("Adjusted diluted EPS was $-0.25 for the quarter.")
    assert eps == -0.25
