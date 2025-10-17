from django.shortcuts import render
from django.http import HttpResponse
from . import species
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import io

def species_identification(request):
    context = {}

    if request.method == "POST" and request.FILES.get("dna_file"):
        dna_file = request.FILES["dna_file"]

        # Read DNA sequence from uploaded file
        dna_sequence = dna_file.read().decode("utf-8").strip()

        # Get species info using Biopython logic
        result = species.identify_species_from_dna(dna_sequence)

        # Store result in session for PDF download
        request.session["species_result"] = result

        # Pass result to template
        context["result"] = result

    return render(request, "species_id.html", context)


def download_report(request):
    # Get result from session
    result = request.session.get("species_result")

    if not result:
        return HttpResponse("No report available.")

    # Generate PDF using ReportLab
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("🔬 Species Identification Report", styles["Title"]))
    story.append(Spacer(1, 12))

    for key, value in result.items():
        story.append(Paragraph(f"<b>{key.replace('_',' ').capitalize()}:</b> {value}", styles["Normal"]))
        story.append(Spacer(1, 12))

    doc.build(story)
    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="species_report.pdf"'
    return response
