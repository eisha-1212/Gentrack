# dna_matcher.py
import os

def read_dna_file(file_path):
    """Read DNA sequence from a file and return as a string."""
    with open(file_path, 'r') as f:
        data = f.read().replace('\n', '').strip()
    return data

def calculate_match_percentage(seq1, seq2):
    """Calculate simple match percentage between two DNA sequences."""
    length = min(len(seq1), len(seq2))
    matches = sum(1 for i in range(length) if seq1[i] == seq2[i])
    return round((matches / length) * 100, 2) if length > 0 else 0

def get_matched_patterns(seq1, seq2):
    """Return the matched DNA patterns for display (simple example)."""
    length = min(len(seq1), len(seq2))
    matched_input = ''.join(seq1[i] if seq1[i] == seq2[i] else '-' for i in range(length))
    matched_sample = ''.join(seq2[i] if seq1[i] == seq2[i] else '-' for i in range(length))
    return matched_input, matched_sample

def match_dna_files(input_file, sample_files):
    """Main function to match input DNA file against multiple sample files."""
    results = []
    input_seq = read_dna_file(input_file)

    for sample_file in sample_files:
        sample_seq = read_dna_file(sample_file)
        percent = calculate_match_percentage(input_seq, sample_seq)
        input_pattern, sample_pattern = get_matched_patterns(input_seq, sample_seq)
        results.append({
            'filename': os.path.basename(sample_file),
            'percent': percent,
            'input_pattern': input_pattern,
            'sample_pattern': sample_pattern,
            # 'download_link': '',  # Will set later in view if needed
        })
    
    return results
