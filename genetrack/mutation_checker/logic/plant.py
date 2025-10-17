import csv
import os

# ------------------------------ Load Gene Mapping ------------------------------
def load_gene_mapping():
    """
    Loads gene_code -> disease_name mapping
    """
    path = os.path.join("datasets/mutation_datasets", "plant_gene_mapping.csv")
    mapping = {}
    with open(path, newline='', encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mapping[int(row["gene_code"])] = row["disease_name"]
    return mapping

# ------------------------------ Load Disease Dataset ------------------------------
def load_disease_dataset():
    """
    Loads disease info from PlantDiseaseDataset.csv
    """
    path = os.path.join("datasets/mutation_datasets", "plant_disease_dataset.csv")
    dataset = {}
    with open(path, newline='', encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            dataset[row["disease_name"]] = {
                "description": row["description"],
                "symptoms": [row["symptom1"], row["symptom2"], row["symptom3"], row["symptom4"]],
                "advice": row["advice"]
            }
    return dataset

# ------------------------------ Map Position to Gene ------------------------------
def map_position_to_gene(pos):
    """
    Map mutation position to gene code.
    For simplicity, assuming gene_code = position if your genes are sequential.
    If you have ranges, replace with interval mapping or dictionary.
    """
    # Example: you can customize ranges if needed
    position_to_gene = {
        range(1, 11): 1,
        range(11, 21): 2,
        range(21, 31): 3,
        range(31, 41): 4,
        range(41, 51): 5,
        range(51, 61): 6,
        range(61, 71): 7,
        range(71, 81): 8,
        range(81, 91): 9,
        range(91, 101): 10,
        range(101, 111): 11,
        range(111, 121): 12,
        range(121, 131): 13,
        range(131, 141): 14,
        range(141, 151): 15,
        range(151, 161): 16,
        range(161, 171): 17,
        range(171, 181): 18,
        range(181, 191): 19,
        range(191, 201): 20,
        range(201, 211): 21,
        range(211, 221): 22,
        range(221, 231): 23,
        range(231, 241): 24,
        range(241, 251): 25,
        range(251, 261): 26,
        range(261, 271): 27,
        range(271, 281): 28,
        range(281, 291): 29,
        range(291, 301): 30
    }
    for rng, gene_code in position_to_gene.items():
        if pos in rng:
            return gene_code
    return None  # unknown gene

# ------------------------------ Analyze Mutations ------------------------------
def analyze_mutations(mutation_positions):
    """
    mutation_positions: list of integers returned by check.py
    returns: dictionary with mutation report
    """
    gene_map = load_gene_mapping()
    disease_dataset = load_disease_dataset()
    report = []

    for pos in mutation_positions:
        gene_code = map_position_to_gene(pos)
        if gene_code is None:
            disease_name = f"Unknown (position {pos})"
            info = {
                "description": "No info available",
                "symptoms": [],
                "advice": "Consult a plant expert."
            }
        else:
            disease_name = gene_map.get(gene_code, f"Unknown (gene {gene_code})")
            info = disease_dataset.get(disease_name, {
                "description": "No info available",
                "symptoms": [],
                "advice": "Consult a plant expert."
            })

        report.append({
            "mutation": pos,
            "gene_code": gene_code,
            "disease": disease_name,
            "description": info["description"],
            "symptoms": info["symptoms"],
            "advice": info["advice"]
        })

    return {"mutations": report}
