import pandas as pd
import os
from Bio import pairwise2

# -----------------------------
# Paths to datasets
# -----------------------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENE_SPECIES_FILE = os.path.join(BASE_DIR, "datasets", "mutation_datasets", "gene_species_dataset.csv")
SPECIES_INFO_FILE = os.path.join(BASE_DIR, "datasets", "mutation_datasets", "species_info_dataset.csv")

# -----------------------------
# Load datasets
# -----------------------------
gene_species_df = pd.read_csv(GENE_SPECIES_FILE)
species_info_df = pd.read_csv(SPECIES_INFO_FILE)

# -----------------------------
# Prepare gene sequence database
# -----------------------------
# Add your known gene sequences here (gene_id -> DNA sequence)
GENE_SEQUENCE_DB = {
    "G001": "ATGCGTACGTTAGCTAGCTAGCTGATCGTACG",
    "G002": "CGTACGATCGATCGATGCTAGCTAGCTAGCTA",
    "G003": "GCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTA",
    "G004": "TACGATCGATCGTACGATCGTAGCTAGCTAGC",
    "G005": "AGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCT",
    # Add all 30 sequences here
}

# -----------------------------
# Function to find gene code from DNA sequence using Biopython
# -----------------------------
def find_gene_code(dna_sequence):
    dna_sequence = dna_sequence.upper().strip()
    best_score = 0
    best_gene = None

    for gene_id, gene_seq in GENE_SEQUENCE_DB.items():
        alignments = pairwise2.align.globalxx(dna_sequence, gene_seq)
        score = alignments[0].score  # first alignment score

        if score > best_score:
            best_score = score
            best_gene = gene_id

    return best_gene

# -----------------------------
# Main function: DNA -> Gene -> Species Info
# -----------------------------
def identify_species_from_dna(dna_sequence):
    result = {}

    gene_code = find_gene_code(dna_sequence)

    if gene_code:
        # Find gene in gene_species_dataset
        gene_match = gene_species_df[gene_species_df["gene_id"].str.upper() == gene_code.upper()]

        if not gene_match.empty:
            gene_name = gene_match.iloc[0]["gene_name"]
            species_name = gene_match.iloc[0]["species_scientific"]

            # Fetch species info
            species_match = species_info_df[species_info_df["species_scientific"].str.lower() == species_name.lower()]

            if not species_match.empty:
                result = {
                    "gene_id": gene_code,
                    "gene_name": gene_name,
                    "species_name": species_match.iloc[0]["species_scientific"],
                    "common_name": species_match.iloc[0]["species_common"],
                    "scientific_name": species_match.iloc[0]["species_scientific"],
                    "taxonomy": species_match.iloc[0]["taxonomy"],
                    "historical_note": species_match.iloc[0]["historical_note"],
                    "geographic_distribution": species_match.iloc[0]["geographic_distribution"],
                    "uses": species_match.iloc[0]["relevance"],
                }
            else:
                result = {"error": f"No species info found for gene {gene_code}"}
        else:
            result = {"error": f"Gene {gene_code} not found in gene dataset."}
    else:
        result = {
            "message": "DNA sequence not recognized. This may be a new species or gene."
        }

    return result
