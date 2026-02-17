#!/usr/bin/env python3
"""
TSP File Parser v2 - Using tsplib95 for TSPLIB-compliant distance calculations.

This version uses the standard tsplib95 library which handles all edge weight types:
- EUC_2D, EUC_3D: Euclidean distance
- CEIL_2D: Ceiling Euclidean distance
- GEO: Geographic distance
- ATT: Pseudo-Euclidean distance
- EXPLICIT: Direct distance matrix (all formats)
- MAN_2D, MAN_3D: Manhattan distance
- MAX_2D, MAX_3D: Maximum distance
"""

import json
import csv
from pathlib import Path

try:
    import tsplib95
except ImportError:
    print("Error: tsplib95 not installed. Run: pip install tsplib95")
    exit(1)


def create_distance_matrix(filepath):
    """Create a distance matrix from a TSP file using tsplib95."""
    problem = tsplib95.load(filepath)

    name = problem.name
    dimension = problem.dimension
    edge_weight_type = problem.edge_weight_type
    edge_weight_format = getattr(problem, 'edge_weight_format', None)

    print(f"Processing: {name}")
    print(f"  Dimension: {dimension}")
    print(f"  Edge Weight Type: {edge_weight_type}")
    if edge_weight_format:
        print(f"  Edge Weight Format: {edge_weight_format}")

    # Get all nodes (1-indexed in TSPLIB)
    nodes = list(problem.get_nodes())

    # Build distance matrix using tsplib95's get_weight()
    matrix = [[0] * dimension for _ in range(dimension)]

    for i, node_i in enumerate(nodes):
        for j, node_j in enumerate(nodes):
            if i != j:
                matrix[i][j] = problem.get_weight(node_i, node_j)

    metadata = {
        'NAME': name,
        'DIMENSION': dimension,
        'EDGE_WEIGHT_TYPE': str(edge_weight_type) if edge_weight_type else '',
        'EDGE_WEIGHT_FORMAT': str(edge_weight_format) if edge_weight_format else '',
    }

    return matrix, metadata


def save_matrix_txt(matrix, output_path, name):
    """Save distance matrix to a text file."""
    with open(output_path, 'w') as f:
        f.write(f"# Distance Matrix for {name}\n")
        f.write(f"# Dimension: {len(matrix)}\n")
        f.write(f"# Format: Each row is a space-separated list of distances\n\n")
        for row in matrix:
            f.write(' '.join(map(str, row)) + '\n')


def save_matrix_json(matrix, output_path, metadata):
    """Save distance matrix to a JSON file with metadata."""
    data = {
        'name': metadata.get('NAME', 'Unknown'),
        'dimension': metadata['DIMENSION'],
        'edge_weight_type': metadata.get('EDGE_WEIGHT_TYPE', ''),
        'matrix': matrix
    }
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)


def save_matrix_csv(matrix, output_path):
    """Save distance matrix to a CSV file."""
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        for row in matrix:
            writer.writerow(row)


def main():
    """Process all TSP files and generate distance matrices."""
    script_dir = Path(__file__).parent
    output_dir = script_dir / 'distance_matrices'
    output_dir.mkdir(exist_ok=True)

    tsp_files = list(script_dir.glob('*.tsp'))

    print(f"Found {len(tsp_files)} TSP files")
    print(f"Using tsplib95 for TSPLIB-compliant distance calculations\n")
    print("=" * 60)

    results = []

    for tsp_file in sorted(tsp_files):
        try:
            matrix, metadata = create_distance_matrix(tsp_file)

            # Save in all formats
            txt_output = output_dir / f"{tsp_file.stem}_matrix.txt"
            save_matrix_txt(matrix, txt_output, metadata.get('NAME', tsp_file.stem))

            json_output = output_dir / f"{tsp_file.stem}_matrix.json"
            save_matrix_json(matrix, json_output, metadata)

            csv_output = output_dir / f"{tsp_file.stem}_matrix.csv"
            save_matrix_csv(matrix, csv_output)

            results.append({
                'name': metadata.get('NAME', tsp_file.stem),
                'dimension': metadata['DIMENSION'],
                'type': metadata.get('EDGE_WEIGHT_TYPE', ''),
                'format': metadata.get('EDGE_WEIGHT_FORMAT', ''),
                'txt_file': txt_output.name,
                'json_file': json_output.name,
                'csv_file': csv_output.name
            })

            print(f"  -> Saved: {txt_output.name}, {json_output.name}, {csv_output.name}")
            print()

        except Exception as e:
            print(f"  ERROR: {e}")
            print()

    # Generate summary
    summary_path = output_dir / 'summary.json'
    with open(summary_path, 'w') as f:
        json.dump(results, f, indent=2)

    print("=" * 60)
    print(f"Processed {len(results)} files successfully")
    print(f"Output directory: {output_dir}")
    print(f"Summary saved to: {summary_path}")


if __name__ == '__main__':
    main()
