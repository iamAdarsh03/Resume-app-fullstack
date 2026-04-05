from django.db import models


class Resume(models.Model):
    file = models.FileField(upload_to="resumes/")
    extracted_text = models.TextField(null=True, blank=True)

    name = models.CharField(max_length=255, blank=True, null=True)
    name_source = models.CharField(
        max_length=20,
        default="unknown"
    )

    email = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    skills = models.TextField(blank=True, null=True)

    score = models.IntegerField(blank=True, null=True)

    # 🔥 NEW (Duplicate detection)
    file_hash = models.CharField(
        max_length=64,
        unique=True,
        null=True,
        blank=True
    )

    # 🔥 NEW (Future proofing)
    parse_status = models.CharField(
        max_length=20,
        default="success"
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name or "Unnamed Resume"

    class Meta:
        db_table = "parserapp_resume"
