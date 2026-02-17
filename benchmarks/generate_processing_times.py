#!/usr/bin/env python3
"""
Generate job processing times for each benchmark dataset.

Processing times are uniformly distributed between the min and max
non-zero values in each dataset's distance matrix.
"""

import json
import csv
import numpy as np
from pathlib import Path


def load_distance_matrix_csv(filepath):
    """Load distance matrix from CSV file."""
    matrix = []
    with open(filepath, 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            matrix.append([int(x) for x in row])
    return np.array(matrix)


def get_min_max_distances(matrix):
    """Get min and max non-zero distances from matrix."""
    # Flatten and exclude zeros (diagonal)
    distances = matrix.flatten()
    non_zero = distances[distances > 0]
    return int(non_zero.min()), int(non_zero.max())


def generate_processing_times(n_customers, p_min, p_max, seed=None):
    """Generate uniformly distributed processing times."""
    if seed is not None:
        np.random.seed(seed)
    # Generate integer processing times
    return np.random.randint(p_min, p_max + 1, size=n_customers).tolist()


def save_processing_times_json(times, output_path, metadata):
    """Save processing times to JSON with metadata."""
    data = {
        'name': metadata['name'],
        'n_customers': metadata['n_customers'],
        'p_min': metadata['p_min'],
        'p_max': metadata['p_max'],
        'seed': metadata['seed'],
        'processing_times': times
    }
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)


def save_processing_times_csv(times, output_path):
    """Save processing times to CSV (one value per line)."""
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['customer_id', 'processing_time'])
        for i, t in enumerate(times):
            writer.writerow([i + 1, t])  # 1-indexed customers (0 is depot)


def main():
    script_dir = Path(__file__).parent
    matrix_dir = script_dir / 'distance_matrices'
    output_dir = script_dir / 'processing_times'
    output_dir.mkdir(exist_ok=True)

    # Fixed seed for reproducibility
    SEED = 42

    csv_files = sorted(matrix_dir.glob('*_matrix.csv'))

    print(f"Found {len(csv_files)} distance matrices")
    print(f"Using seed: {SEED} for reproducibility")
    print("=" * 60)

    results = []

    for csv_file in csv_files:
        name = csv_file.stem.replace('_matrix', '')
        print(f"\nProcessing: {name}")

        # Load distance matrix
        matrix = load_distance_matrix_csv(csv_file)
        n = len(matrix)
        n_customers = n - 1  # Exclude depot (node 0)

        # Get min/max from distance matrix
        p_min, p_max = get_min_max_distances(matrix)
        print(f"  Dimension: {n} (1 depot + {n_customers} customers)")
        print(f"  Distance range: [{p_min}, {p_max}]")

        # Generate processing times
        times = generate_processing_times(n_customers, p_min, p_max, seed=SEED)
        print(f"  Generated {len(times)} processing times")
        print(f"  Sample: {times[:5]}{'...' if len(times) > 5 else ''}")

        metadata = {
            'name': name,
            'n_customers': n_customers,
            'p_min': p_min,
            'p_max': p_max,
            'seed': SEED
        }

        # Save outputs
        json_output = output_dir / f"{name}_processing_times.json"
        save_processing_times_json(times, json_output, metadata)

        csv_output = output_dir / f"{name}_processing_times.csv"
        save_processing_times_csv(times, csv_output)

        print(f"  -> Saved: {json_output.name}, {csv_output.name}")

        results.append({
            'name': name,
            'n_customers': n_customers,
            'p_min': p_min,
            'p_max': p_max,
            'json_file': json_output.name,
            'csv_file': csv_output.name
        })

    # Save summary
    summary_path = output_dir / 'summary.json'
    with open(summary_path, 'w') as f:
        json.dump(results, f, indent=2)

    print("\n" + "=" * 60)
    print(f"Processed {len(results)} datasets")
    print(f"Output directory: {output_dir}")
    print(f"Summary saved to: {summary_path}")


if __name__ == '__main__':
    main()
