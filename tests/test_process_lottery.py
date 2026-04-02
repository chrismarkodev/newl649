import os
import sys
from pathlib import Path

import pandas as pd

# Ensure local package import works for tests
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from process_lottery import compute_days_since_last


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
