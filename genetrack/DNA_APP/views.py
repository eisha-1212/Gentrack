# views.py
import os
import io
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.http import HttpResponse
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from .mongo import db
from .dna_matcher import match_dna_files  # <-- use your existing file

# MongoDB users collection
users_collection = db["users"]

# -------------------- AUTH VIEWS --------------------

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = users_collection.find_one({"username": username, "password": password})
        if user:
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")
    return render(request, 'login.html')


def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if users_collection.find_one({"username": username}):
            messages.error(request, "Username already exists")
            return render(request, 'signup.html')
        users_collection.insert_one({"username": username, "password": password})
        messages.success(request, "Signup successful! Please login.")
        return redirect('login')
    return render(request, 'signup.html')


def forgot_password_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        new_password = request.POST.get('new_password')
        result = users_collection.update_one({"username": username}, {"$set": {"password": new_password}})
        if result.matched_count:
            messages.success(request, "Password updated successfully!")
            return redirect('login')
        else:
            messages.error(request, "Username not found")
    return render(request, 'forgot_password.html')


def dashboard_view(request):
    return render(request, 'dashboard.html')


# -------------------- DNA MATCH VIEW --------------------

# views.py (only modified parts shown)

def dna_match_view(request):
    results = []
    best_match = None

    if request.method == 'POST':
        input_file = request.FILES.get('input_file')
        sample_files = request.FILES.getlist('sample_files')

        if not input_file or not sample_files:
            messages.error(request, "Please upload input and sample DNA files.")
            return render(request, 'dna_match.html')

        fs = FileSystemStorage()
        input_filename = fs.save(input_file.name, input_file)
        sample_filenames = [fs.save(f.name, f) for f in sample_files]

        results = match_dna_files(fs.path(input_filename), [fs.path(f) for f in sample_filenames])

        if results:
            best_match = max(results, key=lambda x: x['percent'])
            # Clean DNA sequences
            best_match["input_pattern"] = clean_sequence(best_match.get("input_pattern", ""))
            best_match["sample_pattern"] = clean_sequence(best_match.get("sample_pattern", ""))

            # Save results in session for PDF
            request.session["report_context"] = {
                "results": results,
                "best_match": best_match
            }


        try:
            os.remove(fs.path(input_filename))
            for f in sample_filenames:
                os.remove(fs.path(f))
        except Exception:
            pass

    return render(request, 'dna_match.html', {"results": results, "best_match": best_match})

def download_pdf(request):
    context = request.session.get("report_context", {})
    if not context:
        messages.error(request, "No DNA match report available to download.")
        return redirect('dna_match')

    html = render_to_string("dna_match_card.html", context)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="dna_report.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response, encoding="UTF-8")
    if pisa_status.err:
        return HttpResponse("Error generating PDF", status=500)

    return response


# to print the file patterns

def clean_sequence(content):
    """
    Removes FASTA headers (lines starting with '>') and joins sequence lines.
    """
    lines = content.splitlines()
    sequence = "".join(line.strip() for line in lines if not line.startswith(">"))
    return sequence