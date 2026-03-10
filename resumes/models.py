
from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import User


class Resume(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("generated", "Generated"),
        # You can easily extend later: ("enhanced", "Enhanced"), ("final", "Final"), etc.
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="resumes",
    )

    job_title = models.CharField(
        max_length=255,
        blank=True,
        help_text="Extracted or user-provided target job title",
    )

    json_data = models.JSONField(
        blank=True,
        null=True,
        help_text="Full structured resume data from AI (personal_info, experience, skills, etc.)",
    )

    cover_letter = models.TextField(
        blank=True,
        null=True,
        help_text="Plain-text version of the generated cover letter",
    )

    html_resume = models.TextField(
        blank=True,
        help_text="HTML-rendered resume (if you implement HTML generation later)",
    )

    html_cover = models.TextField(
        blank=True,
        help_text="HTML-rendered cover letter (if you implement HTML generation later)",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)     # helpful for tracking last edit

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Resume"
        verbose_name_plural = "Resumes"

    def __str__(self):
        title = self.job_title or "Untitled Resume"
        return f"{self.user.username} – {title}"

    @property
    def has_cover_letter(self):
        return bool(self.cover_letter and self.cover_letter.strip())

    @property
    def is_draft(self):
        return self.status == "draft"