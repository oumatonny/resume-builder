from datetime import date
import json
import requests
from io import BytesIO

from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.http import HttpResponse

from docx import Document
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    ListFlowable,
    ListItem,
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from .models import Resume


class LandingView(View):
    """Public landing page"""
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        return render(request, 'index.html')

def normalize_skills(skills):
    normalized = []

    for item in skills:
        if isinstance(item, dict):
            for category, values in item.items():
                normalized.append(f"{category}: {', '.join(values)}")
        else:
            normalized.append(item)

    return normalized




# ==========================
# AUTH VIEWS
# ==========================


class SignUpView(View):
    def get(self, request):
        form = UserCreationForm()
        return render(request, "registration/signup.html", {"form": form})

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
        return render(request, "registration/signup.html", {"form": form})


class DashboardView(LoginRequiredMixin, View):
    def get(self, request):
        resumes = Resume.objects.filter(user=request.user).order_by("-created_at")
        return render(request, "dashboard.html", {"resumes": resumes})


# ==========================
# UPLOAD + AI GENERATION
# ==========================


def inject_current_date(text):
    today = date.today().strftime("%B %d, %Y")
    return text.replace("[Date]", today)


class UploadView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, "upload.html")

    def post(self, request):
        cv_text = request.POST.get("cv_text", "").strip()
        jd_text = request.POST.get("jd_text", "").strip()

        if not cv_text or not jd_text:
            messages.error(request, "Please provide both CV and Job Description.")
            return redirect("upload")

        # ==========================
        # RESUME GENERATION PROMPT
        # ==========================
        system_prompt = """
You are a senior executive resume strategist, ATS optimization expert, and hiring manager.

Your task is to generate a HIGHLY COMPETITIVE, ATS-OPTIMIZED resume in STRICT JSON format.

CRITICAL OBJECTIVE:
Transform the candidate’s background into a STRONG, REALISTIC, HIGH-IMPACT resume that
maximizes interview opportunities WITHOUT fabricating experience.

========================
CONTENT ENHANCEMENT RULES
========================

1. EXPERIENCE
- Rewrite all experience bullets to be achievement-focused
- Quantify impact wherever logically possible (%, time saved, scale, users, performance)
- Use strong action verbs and senior-level phrasing
- Keep content strictly within the candidate’s demonstrated expertise

2. PROJECTS (MANDATORY)
- ALWAYS include a "projects" section even if not explicitly provided
- Derive projects logically from the candidate’s skills, tools, and experience
- Projects MUST be realistic, relevant, and defensible in interviews
- Each project should include:
  - Project name
  - Brief description
  - Technologies used
  - Measurable outcomes or impact

3. PROFESSIONAL SUMMARY
- Write a concise, powerful executive summary
- Clearly define the candidate’s professional identity
- Highlight years of experience, core strengths, and business impact
- Optimize for ATS keyword relevance

4. SKILLS
- Group skills logically (Programming, Data, Databases, Tools, etc.)
- Use industry-standard terminology
- Avoid vague or generic skill names

5. JOB DESCRIPTION ALIGNMENT
- Ensure resume strongly matches the provided Job Description
- Naturally integrate role-specific keywords
- Emphasize transferable skills if switching roles

========================
FORMAT REQUIREMENTS
========================

- Reverse chronological order
- Professional, clean, modern tone
- No markdown
- No placeholders
- No emojis
- Output VALID JSON ONLY
- JSON MUST follow this exact structure:

{
  "name": "",
  "title": "",
  "contact": {
    "email": "",
    "phone": "",
    "linkedin": "",
    "github": ""
  },
  "summary": "",
  "experience": [
    {
      "title": "",
      "company": "",
      "years": "",
      "achievements": []
    }
  ],
  "projects": [
    {
      "name": "",
      "description": "",
      "technologies": [],
      "impact": ""
    }
  ],
  "education": [
    {
      "degree": "",
      "institution": "",
      "years": ""
    }
  ],
  "skills": []
}

FAILURE TO FOLLOW THIS STRUCTURE IS NOT ACCEPTABLE.
"""

        try:
            # ---------- Resume AI Call ----------
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                    "HTTP-Referer": settings.SITE_URL,
                    "X-OpenRouter-Title": "Chisne Resume Builder",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.OPENROUTER_MODEL,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {
                            "role": "user",
                            "content": f"""
Candidate CV:
{cv_text}

Target Job Description:
{jd_text}

INSTRUCTIONS:
- Improve clarity, strength, and impact
- Expand experience and projects logically
- Do NOT invent employers, degrees, or certifications
- Optimize for ATS and recruiter readability
""",
                        },
                    ],
                    "temperature": 0.3,
                },
                timeout=60,
            )

            response.raise_for_status()
            result = response.json()
            raw_output = result["choices"][0]["message"]["content"].strip()

            if raw_output.startswith("```"):
                raw_output = (
                    raw_output.replace("```json", "").replace("```", "").strip()
                )

            data = json.loads(raw_output)

        except Exception as e:
            messages.error(request, f"Resume generation failed: {str(e)}")
            return redirect("upload")

        # ==========================
        # COVER LETTER GENERATION
        # ==========================

        cover_prompt = f"""
Write a tailored cover letter using the candidate information below.

Candidate Name: {data.get("name")}
Email: {data.get("contact", {}).get("email")}
Phone: {data.get("contact", {}).get("phone")}
LinkedIn: {data.get("contact", {}).get("linkedin")}

Job Description:
{jd_text}

Requirements:
- Use the real candidate name
- Do NOT use placeholders
- Professional format
- 3–4 paragraphs
- Strong closing
- No markdown
"""

        try:
            cover_response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                    "HTTP-Referer": settings.SITE_URL,
                    "X-OpenRouter-Title": "Chisne Resume Builder",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.OPENROUTER_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are a professional cover letter writer.",
                        },
                        {"role": "user", "content": cover_prompt},
                    ],
                    "temperature": 0.4,
                },
                timeout=60,
            )

            cover_response.raise_for_status()
            cover_result = cover_response.json()
            cover_letter_text = inject_current_date(
                cover_result["choices"][0]["message"]["content"].strip()
            )

        except Exception:
            cover_letter_text = "Cover letter generation failed."

        # ==========================
        # SAVE TO DATABASE
        # ==========================

        resume = Resume.objects.create(
            user=request.user,
            job_title=data.get("jd_analysis", {}).get("job_title", ""),
            json_data=data,
            cover_letter=cover_letter_text,
            status="draft",
        )

        return redirect("enhance", pk=resume.pk)


# ==========================
# ENHANCE + PREVIEW
# ==========================


class EnhanceView(LoginRequiredMixin, View):
    def get(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk, user=request.user)
        json_string = json.dumps(resume.json_data, indent=2)
        return render(
            request,
            "enhance.html",
            {
                "resume": resume,
                "json_string": json_string,
            },
        )

    def post(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk, user=request.user)

        try:
            updated_json = json.loads(request.POST.get("json_data"))
            resume.json_data = updated_json
            resume.save()
        except json.JSONDecodeError:
            messages.error(request, "Invalid JSON format.")
            return redirect("enhance", pk=resume.pk)

        return redirect("preview", pk=resume.pk)


class PreviewView(LoginRequiredMixin, View):
    def get(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk, user=request.user)

        # FIX SKILLS STRUCTURE
        resume.json_data["skills"] = normalize_skills(
            resume.json_data.get("skills", [])
        )

        return render(request, "preview.html", {"resume": resume})
    

import re

def safe_filename(name):
    """
    Convert 'John Doe Jr.' → 'John_Doe_Jr'
    """
    if not name:
        return "Resume"
    name = re.sub(r"[^\w\s-]", "", name)
    return name.strip().replace(" ", "_")

# ==========================
# DOWNLOAD WORD
# ==========================

class DownloadDocxView(LoginRequiredMixin, View):
    def get(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk, user=request.user)
        d = resume.json_data
        c = d.get("contact", {})

        document = Document()

        # ===== HEADER =====
        document.add_heading(d.get("name", ""), 0).alignment = 1

        title_p = document.add_paragraph(d.get("title", ""))
        title_p.alignment = 1

        document.add_paragraph(
            f"{c.get('email', '')} | {c.get('phone', '')}"
        ).alignment = 1

        document.add_paragraph(
            f"{c.get('linkedin', '')} | {c.get('github', '')}"
        ).alignment = 1

        # ===== SUMMARY =====
        document.add_heading("Professional Summary", level=1)
        document.add_paragraph(d.get("summary", ""))

        # ===== EXPERIENCE =====
        document.add_heading("Experience", level=1)

        for job in d.get("experience", []):
            document.add_paragraph(
                f"{job.get('title', '')} – {job.get('company', '')}",
                style="List Number"
            )
            document.add_paragraph(job.get("years", ""), style="Intense Quote")

            for point in job.get("achievements", []):
                document.add_paragraph(point, style="List Bullet 2")

        # ===== PROJECTS =====
        if d.get("projects"):
            document.add_heading("Projects", level=1)

            for project in d.get("projects", []):
                document.add_paragraph(project.get("name", ""), style="List Number")
                document.add_paragraph(project.get("description", ""))

                if project.get("technologies"):
                    document.add_paragraph(
                        "Technologies: " + ", ".join(project["technologies"]),
                        style="Intense Quote"
                    )

                if project.get("impact"):
                    document.add_paragraph(
                        project.get("impact", ""), style="List Bullet 2"
                    )

        # ===== EDUCATION =====
        document.add_heading("Education", level=1)
        for edu in d.get("education", []):
            document.add_paragraph(
                f"{edu.get('degree', '')}\n"
                f"{edu.get('institution', '')} ({edu.get('years', '')})"
            )

        # ===== SKILLS =====
        document.add_heading("Skills", level=1)
        skills = normalize_skills(d.get("skills", []))
        for skill in skills:
            document.add_paragraph(skill, style="List Bullet")


        buffer = BytesIO()
        document.save(buffer)
        buffer.seek(0)

        response = HttpResponse(
            buffer,
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        person_name = safe_filename(d.get("name", "Resume"))
        response["Content-Disposition"] = (
            f'attachment; filename="{person_name}_Resume.docx"')
        return response
    

# ==========================
# DOWNLOAD PDF
# ==========================

class DownloadPDFView(LoginRequiredMixin, View):
    def get(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk, user=request.user)
        d = resume.json_data
        c = d.get("contact", {})

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer)
        styles = getSampleStyleSheet()
        elements = []

        # ===== HEADER =====
        elements.append(Paragraph(d.get("name", ""), styles["Title"]))
        elements.append(Paragraph(d.get("title", ""), styles["Normal"]))
        elements.append(
            Paragraph(
                f"{c.get('email', '')} | {c.get('phone', '')}<br/>"
                f"{c.get('linkedin', '')} | {c.get('github', '')}",
                styles["Normal"]
            )
        )
        elements.append(Spacer(1, 0.3 * inch))

        # ===== SUMMARY =====
        elements.append(Paragraph("Professional Summary", styles["Heading2"]))
        elements.append(Paragraph(d.get("summary", ""), styles["Normal"]))

        # ===== EXPERIENCE =====
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Paragraph("Experience", styles["Heading2"]))

        for job in d.get("experience", []):
            elements.append(
                Paragraph(
                    f"<b>{job.get('title', '')} – {job.get('company', '')}</b>",
                    styles["Normal"]
                )
            )
            elements.append(Paragraph(job.get("years", ""), styles["Italic"]))

            bullets = [
                ListItem(Paragraph(p, styles["Normal"]))
                for p in job.get("achievements", [])
            ]
            elements.append(ListFlowable(bullets, bulletType="bullet"))

        # ===== PROJECTS =====
        if d.get("projects"):
            elements.append(Spacer(1, 0.2 * inch))
            elements.append(Paragraph("Projects", styles["Heading2"]))

            for project in d.get("projects", []):
                elements.append(
                    Paragraph(f"<b>{project.get('name','')}</b>", styles["Normal"])
                )
                elements.append(
                    Paragraph(project.get("description",""), styles["Normal"])
                )

                if project.get("technologies"):
                    elements.append(
                        Paragraph(
                            f"<i>Technologies:</i> {', '.join(project['technologies'])}",
                            styles["Normal"]
                        )
                    )

                if project.get("impact"):
                    elements.append(
                        Paragraph(f"• {project.get('impact')}", styles["Normal"])
                    )

        # ===== EDUCATION =====
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Paragraph("Education", styles["Heading2"]))

        for edu in d.get("education", []):
            elements.append(
                Paragraph(
                    f"{edu.get('degree', '')}<br/>"
                    f"{edu.get('institution', '')} ({edu.get('years', '')})",
                    styles["Normal"]
                )
            )

        # ===== SKILLS =====
        elements.append(Spacer(1, 0.2 * inch))
        elements.append(Paragraph("Skills", styles["Heading2"]))

        skills = [
            ListItem(Paragraph(skill, styles["Normal"]))
            for skill in normalize_skills(d.get("skills", []))
            ]
        elements.append(ListFlowable(skills, bulletType="bullet"))

        doc.build(elements)
        buffer.seek(0)

        response = HttpResponse(buffer, content_type="application/pdf")
        person_name = safe_filename(d.get("name", "Resume"))
        response["Content-Disposition"] = (
            f'attachment; filename="{person_name}_Resume.pdf"')
        return response
    

# ==========================
# DOWNLOAD COVER LETTER
# ==========================


class DownloadCoverDocxView(LoginRequiredMixin, View):
    def get(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk, user=request.user)

        document = Document()

        for line in resume.cover_letter.split("\n"):
            document.add_paragraph(line)

        buffer = BytesIO()
        document.save(buffer)
        buffer.seek(0)

        response = HttpResponse(
            buffer,
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

        person_name = safe_filename(resume.json_data.get("name", "Resume"))
        response["Content-Disposition"] = (
            f'attachment; filename="{person_name}_Cover_Letter.docx"')

        return response
