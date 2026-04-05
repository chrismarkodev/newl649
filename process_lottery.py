import argparse
from pathlib import Path
from collections import defaultdict

import pandas as pd

DEFAULT_INPUT_FILE = 'data/data_all_l649.csv'
DEFAULT_OUTPUT_FILE = 'data/data_all_l649-processed.csv'

def compute_days_since_last(df, date_col='date', draw_cols=None, bonus_col='bonus', p_cols=None):
    if draw_cols is None:
        draw_cols = ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']
    if p_cols is None:
        p_cols = ['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7']

    if len(p_cols) != len(draw_cols) + 1:
        raise ValueError('Expected 7 p_cols for 6 draw columns + bonus')

    df = df.copy()

    # Keep original order, but computations are easier oldest-to-newest
    df = df.sort_values(date_col, ascending=True)

    for p in p_cols:
        df[p] = 0

    last_seen = {}  # number -> last seen date

    for idx, row in df.iterrows():
        current_date = row[date_col]

        # draw columns d1..d6 mapped to p1..p6
        for i, d_col in enumerate(draw_cols):
            p_col = p_cols[i]
            value = row[d_col]

            if pd.isna(value):
                df.at[idx, p_col] = 0
                continue

            if value in last_seen:
                delta = current_date - last_seen[value]
                df.at[idx, p_col] = int(delta.days)
            else:
                df.at[idx, p_col] = 0

            last_seen[value] = current_date

        # bonus maps to p7
        bonus_value = row.get(bonus_col, None)
        if pd.isna(bonus_value):
            df.at[idx, p_cols[-1]] = 0
        else:
            if bonus_value in last_seen:
                delta = current_date - last_seen[bonus_value]
                df.at[idx, p_cols[-1]] = int(delta.days)
            else:
                df.at[idx, p_cols[-1]] = 0
            last_seen[bonus_value] = current_date

    # preserve descending order for output as requested
    df = df.sort_values(date_col, ascending=False)
    return df


def compute_lowest_occurrence(df, date_col='date', draw_cols=None, bonus_col='bonus', h_cols=None):
    """
    For each draw, compute occurrence count of numbers 1-49 in all PREVIOUS draws.
    Select the 7 numbers with lowest occurrence and write to h1-h7 columns (sorted ascending).
    """
    if draw_cols is None:
        draw_cols = ['d1', 'd2', 'd3', 'd4', 'd5', 'd6']
    if h_cols is None:
        h_cols = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7']

    if len(h_cols) != 7:
        raise ValueError('Expected 7 h_cols')

    df = df.copy()

    # Sort chronologically (oldest to newest) for processing
    df = df.sort_values(date_col, ascending=True)

    # Initialize h columns with 0
    for h in h_cols:
        df[h] = 0

    # Track occurrence count for each number 1-49
    occurrence_count = defaultdict(int)

    for idx, row in df.iterrows():
        # Collect all numbers from current draw (d1-d6 and bonus)
        current_numbers = set()
        
        for d_col in draw_cols:
            value = row[d_col]
            if not pd.isna(value):
                current_numbers.add(int(value))
        
        bonus_value = row.get(bonus_col, None)
        if not pd.isna(bonus_value):
            current_numbers.add(int(bonus_value))

        # Find 7 numbers with lowest occurrence count from 1-49
        # Create list of (count, number) tuples for all numbers 1-49
        all_numbers_count = [(occurrence_count[num], num) for num in range(1, 50)]
        
        # Sort by count ascending, then by number ascending (for tie-breaking)
        all_numbers_count.sort(key=lambda x: (x[0], x[1]))
        
        # Take first 7
        lowest_7 = [num for count, num in all_numbers_count[:7]]
        
        # Sort the selected numbers in ascending order and write to h1-h7
        lowest_7.sort()
        for i, num in enumerate(lowest_7):
            df.at[idx, h_cols[i]] = int(num)

        # Update occurrence counts with current draw (for next iteration)
        for num in current_numbers:
            occurrence_count[num] += 1

    # Restore descending order for output
    df = df.sort_values(date_col, ascending=False)
    return df


def load_lottery_csv(path, date_col='date'):
    df = pd.read_csv(path, parse_dates=[date_col])
    if date_col not in df.columns:
        raise ValueError(f"Missing required date column: {date_col}")
    return df


def save_lottery_csv(df, output_path):
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)


def main():
    parser = argparse.ArgumentParser(description='Process lottery draws and compute days-since-last for p1..p7 and lowest-occurrence for h1..h7')
    parser.add_argument('--date-col', default='date', help='Date column name')
    parser.add_argument('--draw-cols', nargs='+', default=['d1', 'd2', 'd3', 'd4', 'd5', 'd6'], help='Draw columns d1..d6')
    parser.add_argument('--bonus-col', default='bonus', help='Bonus column name')
    parser.add_argument('--p-cols', nargs='+', default=['p1', 'p2', 'p3', 'p4', 'p5', 'p6', 'p7'], help='Output p columns (days since last)')
    parser.add_argument('--h-cols', nargs='+', default=['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7'], help='Output h columns (lowest occurrence)')
    args = parser.parse_args()

    input_path = DEFAULT_INPUT_FILE
    output_path = DEFAULT_OUTPUT_FILE

    df = load_lottery_csv(input_path, date_col=args.date_col)
    
    # Compute days since last
    processed = compute_days_since_last(
        df,
        date_col=args.date_col,
        draw_cols=args.draw_cols,
        bonus_col=args.bonus_col,
        p_cols=args.p_cols,
    )
    
    # Compute lowest occurrence
    processed = compute_lowest_occurrence(
        processed,
        date_col=args.date_col,
        draw_cols=args.draw_cols,
        bonus_col=args.bonus_col,
        h_cols=args.h_cols,
    )

    save_lottery_csv(processed, output_path)
    print(f'Processed {len(processed)} rows, output saved to {output_path}')


if __name__ == '__main__':
    main()
