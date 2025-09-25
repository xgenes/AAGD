from rest_framework import serializers
from .models import PDFDocument, QnAImage, QnAConversation, KnowledgeBase


class PDFDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PDFDocument
        fields = ['id', 'title', 'file', 'uploaded_at', 'content_text']


class QnAImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = QnAImage
        fields = ['id', 'name', 'description', 'image', 'image_url', 'uploaded_at']
    
    def get_image_url(self, obj):
        if obj.image:
            return self.context['request'].build_absolute_uri(obj.image.url)
        return None


class QnAConversationSerializer(serializers.ModelSerializer):
    class Meta:
        model = QnAConversation
        fields = ['id', 'session_id', 'question', 'answer', 'image_path', 'created_at']


class KnowledgeBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = KnowledgeBase
        fields = ['id', 'source_pdf', 'content_chunk', 'chunk_index', 'created_at']


class QuestionSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=1000)
    session_id = serializers.CharField(max_length=100, required=False)
    allow_external = serializers.BooleanField(default=False, required=False)


class AnswerResponseSerializer(serializers.Serializer):
    answer = serializers.CharField()
    image = serializers.CharField(allow_null=True, allow_blank=True)  # Changed from 'image_path' to 'image'
    session_id = serializers.CharField(allow_null=True, allow_blank=True)
    source = serializers.CharField(allow_null=True, allow_blank=True)
