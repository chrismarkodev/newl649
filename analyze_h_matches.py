"""
Analyze h_matches: Compare h1-h7 suggested numbers to drawn numbers d1-d6+bonus
"""

import argparse
import pandas as pd
import numpy as np


def analyze_h_matches(input_file='data/data_all_l649-processed.csv', output_file='data/data_all_l649-analyzed.csv', plot=False):
    """Analyze how well h1-h7 predictions match actual draw numbers."""

    df = pd.read_csv(input_file)
    print(f"Loaded {len(df)} draws from {input_file}")

    h_cols = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7']
    drawn_cols = ['d1', 'd2', 'd3', 'd4', 'd5', 'd6', 'bonus']

    # Validate columns
    missing = [c for c in h_cols + drawn_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in input: {missing}")

    match_counts = []
    draws_with_matches = 0
    perfect_matches = 0
    no_matches = 0

    match_values = []
    row_data = []

    for _, row in df.iterrows():
        h_set = set(int(row[c]) for c in h_cols if pd.notna(row[c]))
        draw_set = set(int(row[c]) for c in drawn_cols if pd.notna(row[c]))

        matched = sorted(h_set & draw_set)
        count = len(matched)

        match_counts.append(count)
        match_values.append(matched)

        if count > 0:
            draws_with_matches += 1
        if count == 7:
            perfect_matches += 1
        if count == 0:
            no_matches += 1

        row_data.append({
            'h_match_count': count,
            'h_match_numbers': ','.join(str(x) for x in matched),
            'h_any_match': count > 0,
        })

    df['h_match_count'] = [r['h_match_count'] for r in row_data]
    df['h_match_numbers'] = [r['h_match_numbers'] for r in row_data]
    df['h_any_match'] = [r['h_any_match'] for r in row_data]

    total = len(match_counts)
    total_mean = np.mean(match_counts)
    total_median = np.median(match_counts)
    total_std = np.std(match_counts, ddof=0)

    hist = np.bincount(match_counts, minlength=8)

    print('\n===== h1-h7 Match Analysis Summary =====')
    print(f'Total draws: {total}')
    print(f'Average matches per draw: {total_mean:.4f}')
    print(f'Median matches per draw: {total_median:.4f}')
    print(f'Std dev matches: {total_std:.4f}')
    print(f'Draws with >=1 match: {draws_with_matches} ({draws_with_matches/total*100:.2f}%)')
    print(f'Perfect matches (7/7): {perfect_matches} ({perfect_matches/total*100:.2f}%)')
    print(f'No matches (0): {no_matches} ({no_matches/total*100:.2f}%)')

    print('\nDistribution (match_count: frequency, pct)')
    for q in range(8):
        if hist[q] > 0:
            print(f'  {q}: {hist[q]} ({hist[q]/total*100:.2f}%)')

    # Optional plotting
    if plot:
        try:
            import matplotlib.pyplot as plt

            fig, axs = plt.subplots(1, 2, figsize=(14, 5))
            axs[0].hist(match_counts, bins=range(0, 9), edgecolor='black', alpha=0.7)
            axs[0].set_title('h1-h7 match count distribution')
            axs[0].set_xlabel('match count')
            axs[0].set_ylabel('frequency')

            axs[1].plot(df.index, df['h_match_count'], marker='o', linestyle='-', markersize=3, alpha=0.6)
            axs[1].axhline(total_mean, color='red', linestyle='--', label=f'mean {total_mean:.2f}')
            axs[1].set_title('h1-h7 match count over draws')
            axs[1].set_xlabel('draw index')
            axs[1].set_ylabel('match count')
            axs[1].legend()

            plt.tight_layout()
            plt.savefig('data/h_match_analysis.png', dpi=150, bbox_inches='tight')
            plt.show()
            print('Saved plot to data/h_match_analysis.png')
        except ImportError:
            print('matplotlib not installed, skipping plots')

    # Save summary output
    df.to_csv(output_file, index=False)
    print(f'Analysis output saved to {output_file}')

    return df


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Analyze h1-h7 vs drawn numbers for lottery data')
    parser.add_argument('--input', default='data/data_all_l649-processed.csv', help='Processed input CSV')
    parser.add_argument('--output', default='data/data_all_l649-analyzed.csv', help='Output CSV')
    parser.add_argument('--plot', action='store_true', help='Show and save plot')

    args = parser.parse_args()
    analyze_h_matches(args.input, args.output, plot=args.plot)
