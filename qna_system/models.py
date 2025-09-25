from django.db import models
from django.utils import timezone


class PDFDocument(models.Model):
    """Model to store PDF documents for knowledge base"""
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='qna_pdfs/')
    uploaded_at = models.DateTimeField(default=timezone.now)
    content_text = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.title


class QnAImage(models.Model):
    """Model to store images for QnA responses"""
    name = models.CharField(max_length=100, unique=True)  # e.g., mf_add, fi_add
    description = models.CharField(max_length=200)  # e.g., "Mutual Fund Add Screen"
    image = models.ImageField(upload_to='qna_images/')
    uploaded_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.name} - {self.description}"


class QnAConversation(models.Model):
    """Model to store QnA conversations"""
    session_id = models.CharField(max_length=100)
    question = models.TextField()
    answer = models.TextField()
    image_path = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.session_id} - {self.question[:50]}..."


class KnowledgeBase(models.Model):
    """Model to store processed knowledge from PDFs"""
    source_pdf = models.ForeignKey(PDFDocument, on_delete=models.CASCADE)
    content_chunk = models.TextField()
    chunk_index = models.IntegerField()
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['source_pdf', 'chunk_index']
    
    def __str__(self):
        return f"{self.source_pdf.title} - Chunk {self.chunk_index}"
