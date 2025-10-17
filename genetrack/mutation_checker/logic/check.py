# mutation_checker/logic/check.py

def compare_files(file1_path, file2_path):
    """
    Compare two DNA sequence files and return mutation positions.
    Supports FASTA, TXT, CPSP formats.
    """
    def read_sequence(file_path):
        with open(file_path, "r") as f:
            lines = f.readlines()
            # Remove headers like > in FASTA
            seq = "".join([line.strip() for line in lines if not line.startswith(">")])
            return seq.upper()

    seq1 = read_sequence(file1_path)
    seq2 = read_sequence(file2_path)

    # Length check
    if len(seq1) != len(seq2):
        return "Sequences must be of same length for mutation checking."

    # Find mutation positions (1-based)
    mutations = [i + 1 for i in range(len(seq1)) if seq1[i] != seq2[i]]

    if not mutations:
        return "NO MUTATION FOUND,\nYOU ARE SAFE😊"

    return mutations
# check.py

def get_mutation_positions(file1_path, file2_path):
    """
    Compare two DNA sequences from files and return mutation positions.
    Returns a list of integers indicating mutation positions.
    """
    with open(file1_path) as f1, open(file2_path) as f2:
        seq1 = f1.read().strip()
        seq2 = f2.read().strip()

    if len(seq1) != len(seq2):
        return "Sequences must be of same length for mutation checking."

    positions = []
    for i, (a, b) in enumerate(zip(seq1, seq2), start=1):
        if a != b:
            positions.append(i)
    return positions if positions else "NO MUTATION FOUND"
