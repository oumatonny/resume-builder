

**Chisne Resume Builder**
Domain: `chisne.co.ke`
Backend: Django 5.x
AI Provider: OpenRouter API

You can replace your existing README with this.

---

# 📄 README.md

---

# 🚀 Chisne Resume Builder

**Domain:** [https://chisne.co.ke](https://chisne.co.ke)
**Framework:** Django 5.x
**Database:** PostgreSQL (Production) / SQLite (Development)
**AI Provider:** OpenRouter API
**Purpose:** AI-powered ATS-optimized resume & cover letter generator.

---

## 🌟 Overview

Chisne Resume Builder is a modern SaaS-style Django web application that:

* Accepts user CV uploads (PDF, DOCX, TXT, etc.)
* Accepts job descriptions (paste or file upload)
* Uses AI (via OpenRouter) to:

  * Extract structured resume data
  * Analyze job requirements
  * Detect missing/weak sections
  * Generate a perfectly tailored ATS-optimized resume
  * Generate a professional cover letter
* Allows preview in-browser
* Allows download as:

  * 📄 PDF (WeasyPrint)
  * 📝 DOCX (python-docx)

The platform is built to be clean, minimal, conversion-focused, and scalable.

---

# 🏗️ Complete Project Structure

```
chisne_resume_builder/
│
├── manage.py
├── requirements.txt
├── .env
├── README.md
│
├── chisne/                  # Django project config
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── resumes/                 # Core application
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   ├── services/            # AI logic (recommended structure)
│   │   ├── openrouter.py
│   │   └── resume_builder.py
│   └── utils/
│       ├── file_extractors.py
│       └── pdf_generator.py
│
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── upload.html
│   ├── enhance.html
│   ├── preview.html
│   └── registration/
│       ├── login.html
│       └── signup.html
│
├── static/
│
└── media/
```

---

# 🧠 Application Flow (3-Step Wizard)

## 1️⃣ Authentication

* Email/Username signup
* Login
* Auto-redirect to dashboard
* Protected routes via `LoginRequiredMixin`

---

## 2️⃣ Step 1: Upload & AI Analyze

User submits:

* CV text or file
* Job Description text or file

Backend:

* Extracts text from files (PDF/DOCX)
* Sends prompt to OpenRouter
* Enforces strict JSON structure
* Stores structured data in `Resume` model

---

## 3️⃣ Step 2: Enhancement Form

* Pre-filled structured data
* Editable dynamic sections:

  * Experience
  * Education
  * Skills
  * Certifications
* Highlights missing sections based on AI analysis

---

## 4️⃣ Step 3: Resume & Cover Letter Generation

Two AI calls:

### Resume Generation

* One-page
* ATS-optimized
* Keyword-rich
* Clean semantic HTML

### Cover Letter Generation

* 300–400 words
* Natural tone
* Keyword aligned

---

# 🗄️ Database Model

### Resume Model

```python
class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job_title = models.CharField(max_length=255, blank=True)
    json_data = models.JSONField(blank=True, null=True)
    html_resume = models.TextField(blank=True)
    html_cover = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="draft")
    created_at = models.DateTimeField(auto_now_add=True)
```

---

# 🤖 AI Integration (OpenRouter)

Chisne uses OpenRouter as a unified AI gateway.

Advantages:

* Access to GPT-5.2, Claude, Gemini, etc.
* Easy model switching
* Transparent pricing
* Streaming support

---

## Example OpenRouter Integration (Django Service Layer)

`resumes/services/openrouter.py`

```python
import requests
import json
from django.conf import settings

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def call_openrouter(messages, model=None):
    response = requests.post(
        url=OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "HTTP-Referer": settings.SITE_URL,
            "X-OpenRouter-Title": "Chisne Resume Builder",
            "Content-Type": "application/json"
        },
        data=json.dumps({
            "model": model or settings.OPENROUTER_MODEL,
            "messages": messages
        })
    )

    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]
```

---

# ⚙️ Environment Variables (.env)

```
SECRET_KEY=django-insecure-change-this
DEBUG=True

# Database
USE_POSTGRES=False
POSTGRES_DB=chisne
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# OpenRouter
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=openai/gpt-5.2
SITE_URL=http://127.0.0.1:8000
```

---

# 📦 requirements.txt

```
Django==5.0.4
psycopg2-binary==2.9.9
python-dotenv==1.0.1
requests==2.31.0
pdfplumber==0.11.0
PyMuPDF==1.24.1
python-docx==1.1.0
weasyprint==62.3
Pillow==10.3.0
```

---

# 💻 Setup Instructions

## 1️⃣ Create Virtual Environment

```
python -m venv venv
```

Windows:

```
venv\Scripts\activate
```

Mac/Linux:

```
source venv/bin/activate
```

---

## 2️⃣ Install Dependencies

```
pip install -r requirements.txt
```

---

## 3️⃣ Create .env File

Add OpenRouter key.

---

## 4️⃣ Run Migrations

```
python manage.py makemigrations
python manage.py migrate
```

---

## 5️⃣ Create Superuser (Optional)

```
python manage.py createsuperuser
```

---

## 6️⃣ Run Server

```
python manage.py runserver
```

Visit:

```
http://127.0.0.1:8000
```

---

# 📄 PDF Generation

Uses **WeasyPrint** for production-quality rendering.

Advantages:

* Full CSS support
* Proper A4 formatting
* Clean typography
* Professional layout

---

# 📝 DOCX Generation

Uses `python-docx` to:

* Convert structured resume into Word document
* Add headings
* Bullet formatting
* Maintain ATS compatibility

---

# 🎨 Frontend Stack

* Tailwind CSS (CDN)
* Flowbite (optional)
* Alpine.js (dynamic enhancement form)
* Fully responsive
* Soft Blue theme (#3b82f6)

---

# 🔐 Security

* LoginRequiredMixin on all resume routes
* CSRF protection
* Environment variables for secrets
* No API keys stored in code
* JSON validation before DB storage

---

# 🚀 Production Deployment (Recommended)

* PostgreSQL
* Gunicorn
* Nginx
* HTTPS via Let's Encrypt
* DEBUG=False
* Proper ALLOWED_HOSTS

---

# 🔮 Future Roadmap

* M-Pesa payment integration
* Stripe subscription tiers
* Resume version history
* Resume scoring system
* AI feedback suggestions
* Multi-template selection
* Admin analytics dashboard
* Token usage tracking

---

# 🏆 Why This Project Is Strong

* Clean Django architecture
* Service-layer AI abstraction
* Model-switch flexibility (OpenRouter)
* SaaS-ready structure
* Production-scalable
* ATS-focused resume logic
* Modern minimal UI

---

# 📬 Support

Built for chisne.co.ke
For support, contact the development team.

---

# 🎯 Final Notes

You now have a:

* Fully structured
* AI-powered
* Production-ready
* Extensible SaaS foundation

If you'd like next:

* Refactor entire project to proper service-layer architecture
* Implement streaming AI responses
* Add usage-based billing logic
* Add resume scoring algorithm
* Add real file parsing pipeline
* Harden OpenRouter retry logic

Tell me what level you want to take this to.

This can absolutely become a premium Kenyan SaaS product.
