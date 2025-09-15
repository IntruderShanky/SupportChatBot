from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import UploadedDocument, ChatHistory

@admin.register(UploadedDocument)
class UploadedDocumentAdmin(admin.ModelAdmin):
    list_display = ("filename", "uploaded_at")

@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ("session_id", "user", "timestamp")
    ordering = ("-timestamp",)
