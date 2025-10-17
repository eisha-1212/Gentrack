from django.shortcuts import render
from django.http import HttpResponse, FileResponse
from .logic import check
from .logic import human, plant, animal  # ✅ species-specific logic

import os
import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


# ------------------------------
# 1. Dashboard
# ------------------------------
def mutation_dashboard_view(request):
    return render(request, "mutation_checker/mutation_dashboard.html")


# ------------------------------
# 2. Mutation Page
# ------------------------------
def mutation_view(request, species):
    """
    Handles mutation checking for human, plant, or animal.
    """
    if request.method == "POST":
        file1 = request.FILES.get("file1")
        file2 = request.FILES.get("file2")

        if not file1 or not file2:
            return render(request, "mutation_checker/mutation.html", {
                "species": species.capitalize(),
                "error": "Please upload two DNA files."
            })

        try:
            # ✅ Step 1: Save files to temp storage
            base_dir = "uploads"
            os.makedirs(base_dir, exist_ok=True)

            file1_path = os.path.join(base_dir, file1.name)
            file2_path = os.path.join(base_dir, file2.name)

            with open(file1_path, "wb+") as f:
                for chunk in file1.chunks():
                    f.write(chunk)

            with open(file2_path, "wb+") as f:
                for chunk in file2.chunks():
                    f.write(chunk)

            # ✅ Step 2: Compare DNA sequences
            mutations = check.compare_files(file1_path, file2_path)

        except Exception as e:
            return render(request, "mutation_checker/mutation.html", {
                "species": species.capitalize(),
                "error": str(e)
            })

        # ✅ Step 3: Handle NO mutation case
        if isinstance(mutations, str):  # "NO MUTATION FOUND" or error
            return render(request, "mutation_checker/mutation.html", {
                "species": species.capitalize(),
                "status": "no_mutation",
                "message": mutations
            })

        # ✅ Step 4: Analyze mutations using species-specific logic
        species_lower = species.lower()
        if species_lower == "human":
            report = human.analyze_mutations(mutations)
        elif species_lower == "plant":
            report = plant.analyze_mutations(mutations)
        elif species_lower == "animal":
            report = animal.analyze_mutations(mutations)
        else:
            report = {"error": "Unknown species"}

        # ✅ Step 5: Save to session for PDF download
        request.session["last_report"] = report
        request.session["last_mutations"] = mutations

        # ✅ Step 6: Render results
        return render(request, "mutation_checker/mutation.html", {
            "species": species.capitalize(),
            "status": "mutation",
            "mutations": mutations,
            "report": report,
        })

    # GET request → just load form
    return render(request, "mutation_checker/mutation.html", {
        "species": species.capitalize()
    })


# ------------------------------
# 3. Download Report (PDF)
# ------------------------------
import io
from django.http import FileResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

def download_report(request, species):
    """
    Generate and download mutation report as PDF for a given species.
    """
    report = request.session.get("last_report", None)
    mutations = request.session.get("last_mutations", None)

    if not report:
        return HttpResponse("No report available. Please run mutation check first.")

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(1 * inch, height - 1 * inch, f" Mutation Report - {species.capitalize()}")

    # Mutation positions
    p.setFont("Helvetica", 12)
    positions_str = ', '.join(str(pos) for pos in mutations) if mutations else "None"
    p.drawString(1 * inch, height - 1.4 * inch, f"Mutation Positions: {positions_str}")

    # Diseases section
    y = height - 1.8 * inch
    p.setFont("Helvetica-Bold", 13)
    p.drawString(1 * inch, y, "DISEASES IT CAN LEAD TO:")
    y -= 0.3 * inch

    for item in report.get("mutations", []):
        if y < 1 * inch:  # new page if needed
            p.showPage()
            y = height - 1 * inch
        p.setFont("Helvetica-Bold", 12)
        p.drawString(1 * inch, y, item["disease"])
        y -= 0.2 * inch

        p.setFont("Helvetica", 11)
        p.drawString(1 * inch, y, f"Description: {item['description']}")
        y -= 0.2 * inch

        if item["symptoms"]:
            p.drawString(1 * inch, y, "Symptoms: " + ", ".join(item["symptoms"]))
            y -= 0.2 * inch

        p.drawString(1 * inch, y, f"Advice: {item['advice']}")
        y -= 0.4 * inch

    # Save PDF
    p.save()
    buffer.seek(0)

    return FileResponse(buffer, as_attachment=True, filename=f"{species}_mutation_report.pdf")
