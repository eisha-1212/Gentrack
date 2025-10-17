import os
import csv
import requests
from .check import get_mutation_positions  # Use your check.py function

# ------------------------------ 1. Load disease dataset ------------------------------
def load_disease_dataset():
    dataset_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "datasets", "mutation_datasets", "human_disease_dataset.csv"
    )

    diseases = {}
    try:
        with open(dataset_path, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                disease = row["disease_name"].strip()
                diseases[disease] = {
                    "description": row["description"].strip(),
                    "symptoms": [
                        row.get("symptom1", "").strip(),
                        row.get("symptom2", "").strip(),
                        row.get("symptom3", "").strip(),
                        row.get("symptom4", "").strip()
                    ],
                    "advice": row["advice"].strip()
                }
    except Exception as e:
        return None, str(e)

    return diseases, None

# ------------------------------ 2. Load gene → disease mapping ------------------------------
def load_gene_mapping():
    mapping_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "datasets", "mutation_datasets", "human_gene_mapping.csv"
    )
    mapping = {}
    try:
        with open(mapping_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                mapping[row["gene_code"].strip()] = row["disease_name"].strip()
    except Exception as e:
        return None, str(e)
    return mapping, None

# ------------------------------ 3. Fetch gene code from API ------------------------------
def fetch_gene_from_ncbi(position):
    """
    Query NCBI Variation Services API.
    For demo, return a gene code.
    """
    try:
        url = f"https://api.ncbi.nlm.nih.gov/variation/v0/refsnp/{position}"
        response = requests.get(url, headers={"Content-Type": "application/json"})

        if response.status_code == 200:
            data = response.json()
            if "primary_snapshot_data" in data:
                ann = data["primary_snapshot_data"]
                if "allele_annotations" in ann and ann["allele_annotations"]:
                    genes = ann["allele_annotations"][0].get("assembly_annotation", [])
                    if genes and "genes" in genes[0] and genes[0]["genes"]:
                        return genes[0]["genes"][0].get("locus", None)
        return None
    except Exception:
        return None

# ------------------------------ 4. Analyze mutations ------------------------------
def analyze_mutations(positions):
    if isinstance(positions, str):
        return {"result": positions}  # "NO MUTATION FOUND"

    # Load datasets
    diseases, err = load_disease_dataset()
    if err:
        return {"error": err}
    gene_map, err2 = load_gene_mapping()
    if err2:
        return {"error": err2}

    results = []
    for pos in positions:
        gene_code = fetch_gene_from_ncbi(pos)
        # Map gene code → disease name from CSV
        disease_name = gene_map.get(gene_code, gene_code or "Unknown")

        if disease_name in diseases:
            results.append({
                "position": pos,
                "disease": disease_name,
                "description": diseases[disease_name]["description"],
                "symptoms": diseases[disease_name]["symptoms"],
                "advice": diseases[disease_name]["advice"]
            })
        else:
            results.append({
                "position": pos,
                "disease": disease_name,
                "description": "No info available",
                "symptoms": [],
                "advice": "Consult a medical expert."
            })

    return {"mutations": results}
