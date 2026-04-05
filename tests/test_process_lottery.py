import os
import sys
from pathlib import Path

import pandas as pd

# Ensure local package import works for tests
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from process_lottery import compute_days_since_last, compute_lowest_occurrence


def test_compute_days_since_last_simple():
    data = {
        'date': pd.to_datetime(['2026-01-01', '2026-01-04', '2026-01-06']),
        'd1': [1, 2, 1],
        'd2': [3, 4, 5],
        'd3': [6, 7, 8],
        'd4': [9, 10, 11],
        'd5': [12, 13, 14],
        'd6': [15, 16, 17],
        'bonus': [18, 19, 20],
    }
    df = pd.DataFrame(data)

    result = compute_days_since_last(df, date_col='date')

    # because we sort descending output, first row is 2026-01-06
    row_latest = result.iloc[0]
    assert row_latest['p1'] == 5  # 1 last seen on 2026-01-01 -> 5 days
    assert row_latest['p2'] == 0  # 5 first seen
    assert row_latest['p7'] == 0  # 20 first seen

    row_middle = result.iloc[1]
    assert row_middle['p1'] == 0  # 2 first seen
    assert row_middle['p7'] == 0  # 19 first seen

    row_oldest = result.iloc[2]
    assert row_oldest['p1'] == 0
    assert row_oldest['p7'] == 0


def test_compute_lowest_occurrence_first_draw():
    """First draw should produce numbers 1-7 (all have 0 prior occurrences)"""
    data = {
        'date': pd.to_datetime(['2026-01-01']),
        'd1': [10],
        'd2': [20],
        'd3': [30],
        'd4': [40],
        'd5': [5],
        'd6': [15],
        'bonus': [25],
    }
    df = pd.DataFrame(data)

    result = compute_lowest_occurrence(df, date_col='date')
    
    row = result.iloc[0]
    for i in range(1, 8):
        assert row[f'h{i}'] == i, f"Expected h{i}={i}, got {row[f'h{i}']}"


def test_compute_lowest_occurrence_multiple_draws():
    """
    Test with 3 draws:
    - Draw 1: numbers 1,2,3,4,5,6,7 (first draw, h1-h7 = 1-7)
    - Draw 2: numbers 8,9,10,11,12,13,14 (1-7 have count 1, all others 0, so h1-h7 = 8-14)
    - Draw 3: numbers 1,2,3,8,9,10,11 (1-14 all have count 1, 15-49 have count 0, so h1-h7 = 15-21)
    """
    data = {
        'date': pd.to_datetime(['2026-01-01', '2026-01-02', '2026-01-03']),
        'd1': [1, 8, 1],
        'd2': [2, 9, 2],
        'd3': [3, 10, 3],
        'd4': [4, 11, 8],
        'd5': [5, 12, 9],
        'd6': [6, 13, 10],
        'bonus': [7, 14, 11],
    }
    df = pd.DataFrame(data)

    result = compute_lowest_occurrence(df, date_col='date')
    
    # Sort back to chronological order for easier testing
    result = result.sort_values('date', ascending=True)
    
    # First draw: all numbers have 0 prior occurrence, so pick 1-7
    row1 = result.iloc[0]
    expected_h1 = [1, 2, 3, 4, 5, 6, 7]
    for i, expected in enumerate(expected_h1, start=1):
        assert row1[f'h{i}'] == expected, f"First draw h{i}: expected {expected}, got {row1[f'h{i}']}"

    # Second draw: 1-7 each have count 1 (from draw 1), numbers 8-49 have count 0
    # So h1-h7 should be 8-14 (lowest count 0 numbers)
    row2 = result.iloc[1]
    expected_h2 = [8, 9, 10, 11, 12, 13, 14]
    for i, expected in enumerate(expected_h2, start=1):
        assert row2[f'h{i}'] == expected, f"Second draw h{i}: expected {expected}, got {row2[f'h{i}']}"

    # Third draw: 1-14 all have count 1 (appeared in prev draws), 15-49 have count 0
    # Lowest occurrence: 15-49 all have count 0
    # We should get: 15, 16, 17, 18, 19, 20, 21 (ascending order)
    row3 = result.iloc[2]
    expected_h3 = [15, 16, 17, 18, 19, 20, 21]
    for i, expected in enumerate(expected_h3, start=1):
        assert row3[f'h{i}'] == expected, f"Third draw h{i}: expected {expected}, got {row3[f'h{i}']}"


def test_compute_lowest_occurrence_ascending_order():
    """Verify that h1-h7 are always in ascending order"""
    data = {
        'date': pd.to_datetime(['2026-01-01', '2026-01-02']),
        'd1': [49, 1],
        'd2': [48, 2],
        'd3': [47, 3],
        'd4': [46, 4],
        'd5': [45, 5],
        'd6': [44, 6],
        'bonus': [43, 7],
    }
    df = pd.DataFrame(data)

    result = compute_lowest_occurrence(df, date_col='date')
    result = result.sort_values('date', ascending=True)
    
    # Second draw: h values should be 1-7 in ascending order
    row2 = result.iloc[1]
    h_values = [row2[f'h{i}'] for i in range(1, 8)]
    assert h_values == sorted(h_values), f"h1-h7 not in ascending order: {h_values}"
    assert h_values == [1, 2, 3, 4, 5, 6, 7]


def test_compute_lowest_occurrence_excludes_current_draw():
    """Verify that the current draw is not included in occurrence count"""
    data = {
        'date': pd.to_datetime(['2026-01-01', '2026-01-02']),
        'd1': [1, 1],  # 1 appears in both draws
        'd2': [2, 2],
        'd3': [3, 3],
        'd4': [4, 4],
        'd5': [5, 5],
        'd6': [6, 6],
        'bonus': [7, 7],
    }
    df = pd.DataFrame(data)

    result = compute_lowest_occurrence(df, date_col='date')
    result = result.sort_values('date', ascending=True)
    
    # Second draw: numbers 1-7 should have count 1 each (from first draw only)
    # So h1-h7 should suggest 8-14 (all with count 0)
    row2 = result.iloc[1]
    expected_h2 = [8, 9, 10, 11, 12, 13, 14]
    for i, expected in enumerate(expected_h2, start=1):
        assert row2[f'h{i}'] == expected, f"Second draw h{i}: expected {expected}, got {row2[f'h{i}']}"
