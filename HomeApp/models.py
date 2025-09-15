# Create your models here.
from django.db import models


class UploadedDocument(models.Model):
    session_id = models.CharField(max_length=200, blank=True, null=True)
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    # store raw text for auditing / search
    text = models.TextField()

    def __str__(self):
        return f"{self.filename} ({self.uploaded_at})"


class ChatHistory(models.Model):
    session_id = models.CharField(max_length=100, db_index=True)
    user = models.CharField(max_length=50, default="user")
    message = models.TextField()
    response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.session_id}: {self.message[:40]}"
