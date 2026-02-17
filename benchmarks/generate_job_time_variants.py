#!/usr/bin/env python3
"""
Generate job time variants from base job times.

Creates:
- job_times_2x: base times × 2
- job_times_5x: base times × 5
- 1R10: 10 files where each job is multiplied by random int [1, 10]
- 1R20: 10 files where each job is multiplied by random int [1, 20]
"""

import json
import csv
import numpy as np
from pathlib import Path


def load_base_job_times(filepath):
    """Load base job times from JSON file."""
    with open(filepath, 'r') as f:
        data = json.load(f)
    return data['processing_times'], data


def save_job_times_json(times, output_path, metadata):
    """Save job times to JSON with metadata."""
    data = {
        'name': metadata['name'],
        'n_customers': metadata['n_customers'],
        'variant': metadata.get('variant', 'base'),
        'job_times': times
    }
    if 'multiplier' in metadata:
        data['multiplier'] = metadata['multiplier']
    if 'seed' in metadata:
        data['seed'] = metadata['seed']

    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)


def save_job_times_csv(times, output_path):
    """Save job times to CSV."""
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['customer_id', 'job_time'])
        for i, t in enumerate(times):
            writer.writerow([i + 1, t])


def save_job_times_txt(times, output_path):
    """Save job times to text file (single column)."""
    with open(output_path, 'w') as f:
        for t in times:
            f.write(f"{t}\n")


def create_fixed_multiplier_variant(base_times, multiplier):
    """Multiply all job times by a fixed value."""
    return [int(t * multiplier) for t in base_times]


def create_random_multiplier_variant(base_times, min_mult, max_mult, seed):
    """Multiply each job time by a random integer in [min_mult, max_mult]."""
    np.random.seed(seed)
    multipliers = np.random.randint(min_mult, max_mult + 1, size=len(base_times))
    return [int(t * m) for t, m in zip(base_times, multipliers)]


def main():
    script_dir = Path(__file__).parent

    datasets = [
        "bays29", "berlin52", "dsj1000", "eil101", "eil51",
        "gr17", "gr202", "gr21", "gr24", "gr431",
        "gr48", "gr666", "kroA100", "rat783"
    ]

    BASE_SEED = 42

    print("Generating job time variants")
    print("=" * 60)

    for dataset in datasets:
        dataset_dir = script_dir / dataset
        base_dir = dataset_dir / 'job_times_base'

        # Find base job times file
        base_json = list(base_dir.glob('*_processing_times.json'))[0]
        base_times, base_data = load_base_job_times(base_json)

        print(f"\n{dataset}: {len(base_times)} jobs")

        metadata_base = {
            'name': dataset,
            'n_customers': len(base_times)
        }

        # === job_times_2x ===
        dir_2x = dataset_dir / 'job_times_2x'
        dir_2x.mkdir(exist_ok=True)
        times_2x = create_fixed_multiplier_variant(base_times, 2)
        metadata = {**metadata_base, 'variant': '2x', 'multiplier': 2}
        save_job_times_json(times_2x, dir_2x / 'job_times.json', metadata)
        save_job_times_csv(times_2x, dir_2x / 'job_times.csv')
        save_job_times_txt(times_2x, dir_2x / 'job_times.txt')
        print(f"  Created job_times_2x")

        # === job_times_5x ===
        dir_5x = dataset_dir / 'job_times_5x'
        dir_5x.mkdir(exist_ok=True)
        times_5x = create_fixed_multiplier_variant(base_times, 5)
        metadata = {**metadata_base, 'variant': '5x', 'multiplier': 5}
        save_job_times_json(times_5x, dir_5x / 'job_times.json', metadata)
        save_job_times_csv(times_5x, dir_5x / 'job_times.csv')
        save_job_times_txt(times_5x, dir_5x / 'job_times.txt')
        print(f"  Created job_times_5x")

        # === 1R10: 10 files with random multiplier [1, 10] ===
        dir_1r10 = dataset_dir / '1R10'
        dir_1r10.mkdir(exist_ok=True)
        for i in range(1, 11):
            seed = BASE_SEED + i
            times_rand = create_random_multiplier_variant(base_times, 1, 10, seed)
            metadata = {**metadata_base, 'variant': f'1R10_v{i}', 'multiplier': '1-10 random', 'seed': seed}
            save_job_times_json(times_rand, dir_1r10 / f'job_times_{i}.json', metadata)
            save_job_times_csv(times_rand, dir_1r10 / f'job_times_{i}.csv')
            save_job_times_txt(times_rand, dir_1r10 / f'job_times_{i}.txt')
        print(f"  Created 1R10 (10 variants)")

        # === 1R20: 10 files with random multiplier [1, 20] ===
        dir_1r20 = dataset_dir / '1R20'
        dir_1r20.mkdir(exist_ok=True)
        for i in range(1, 11):
            seed = BASE_SEED + 100 + i  # Different seed range from 1R10
            times_rand = create_random_multiplier_variant(base_times, 1, 20, seed)
            metadata = {**metadata_base, 'variant': f'1R20_v{i}', 'multiplier': '1-20 random', 'seed': seed}
            save_job_times_json(times_rand, dir_1r20 / f'job_times_{i}.json', metadata)
            save_job_times_csv(times_rand, dir_1r20 / f'job_times_{i}.csv')
            save_job_times_txt(times_rand, dir_1r20 / f'job_times_{i}.txt')
        print(f"  Created 1R20 (10 variants)")

    print("\n" + "=" * 60)
    print("Done! Created variants for all datasets:")
    print("  - job_times_2x (base × 2)")
    print("  - job_times_5x (base × 5)")
    print("  - 1R10/ (10 files, each job × random[1-10])")
    print("  - 1R20/ (10 files, each job × random[1-20])")


if __name__ == '__main__':
    main()
