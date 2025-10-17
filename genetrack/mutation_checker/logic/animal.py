import os
import pandas as pd
from django.conf import settings

# -----------------------------
# File paths
# -----------------------------
gene_file = os.path.join(
    settings.BASE_DIR, "datasets", "mutation_datasets", "animal_gene_mapping.csv"
)
disease_file = os.path.join(
    settings.BASE_DIR, "datasets", "mutation_datasets", "animal_disease_dataset.csv"
)

# -----------------------------
# 1. Load mapping: mutation_position → disease_name
# -----------------------------
def load_gene_mapping(file_path=gene_file):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Animal gene dataset not found at: {file_path}")

    df = pd.read_csv(file_path, encoding="utf-8-sig")
    df.columns = [c.strip().lower() for c in df.columns]
    df["mutation_position"] = df["mutation_position"].astype(int)

    required = {"mutation_position", "disease_name"}
    if not required.issubset(df.columns):
        raise ValueError(f"animal_gene_mapping must contain {required}. Found: {df.columns.tolist()}")

    return dict(zip(df["mutation_position"], df["disease_name"]))

# -----------------------------
# 2. Load disease details
# -----------------------------
def load_disease_dataset(file_path=disease_file):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Animal disease dataset not found at: {file_path}")

    df = pd.read_csv(file_path, encoding="utf-8-sig")

    required = {"disease_name", "description", "symptom1", "symptom2", "symptom3", "symptom4", "advice"}
    if not required.issubset(df.columns):
        raise ValueError(f"animal_disease_dataset must contain {required}")

    disease_dict = {}
    for _, row in df.iterrows():
        disease_dict[row["disease_name"]] = {
            "description": row["description"],
            "symptoms": [row["symptom1"], row["symptom2"], row["symptom3"], row["symptom4"]],
            "advice": row["advice"],
        }
    return disease_dict

# -----------------------------
# 3. Analyze mutations
# -----------------------------
def analyze_mutations(positions, gene_file=gene_file, disease_file=disease_file):
    """
    Given mutation positions → fetch disease name → fetch disease details.
    Returns a dictionary with 'mutations' key, compatible with download_report.
    """
    gene_mapping = load_gene_mapping(gene_file)
    disease_mapping = load_disease_dataset(disease_file)

    results = []
    for pos in positions:
        disease_name = gene_mapping.get(pos, "Unknown Disease")

        if disease_name != "Unknown Disease" and disease_name in disease_mapping:
            disease_info = disease_mapping[disease_name]
        else:
            disease_info = {
                "description": "No description available",
                "symptoms": ["Not available", "Not available", "Not available", "Not available"],
                "advice": "No advice available",
            }

        results.append({
            "mutation_name": f"Mutation {pos}",
            "disease": disease_name,  # ✅ correct key
            "description": disease_info["description"],
            "symptoms": disease_info["symptoms"],
            "advice": disease_info["advice"],
        })

    # Return as dict with 'mutations' key
    return {"mutations": results}

# -----------------------------
# 4. Standalone test
# -----------------------------
if __name__ == "__main__":
    test_mutations = [1, 2, 20, 99]
    report = analyze_mutations(test_mutations)
    for r in report["mutations"]:
        print(f"\n🧬 {r['mutation_name']}")
        print(f"Disease: {r['disease']}")
        print(f"Description: {r['description']}")
        print("Symptoms: " + ", ".join(r["symptoms"]))
        print(f"Advice: {r['advice']}")
