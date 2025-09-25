from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.http import JsonResponse
from .models import PDFDocument, QnAImage, QnAConversation
from .serializers import (
    PDFDocumentSerializer, QnAImageSerializer, QnAConversationSerializer,
    QuestionSerializer, AnswerResponseSerializer
)
from .services import QnAService, ImageManagementService
import uuid


@api_view(['POST'])
def ask_question(request):
    """Handle QnA questions"""
    serializer = QuestionSerializer(data=request.data)
    if serializer.is_valid():
        question = serializer.validated_data['question']
        session_id = serializer.validated_data.get('session_id', str(uuid.uuid4()))
        allow_external = serializer.validated_data.get('allow_external', False)
        
        # Generate answer
        qna_service = QnAService()
        result = qna_service.generate_answer(question, session_id, allow_external_answers=allow_external)
        
        response_data = {
            'answer': result['answer'],
            'image': result['image'],  # Changed from 'image_path' to 'image' to match specification
            'session_id': session_id,
            'source': result.get('source', 'unknown')
        }
        
        response_serializer = AnswerResponseSerializer(data=response_data)
        if response_serializer.is_valid():
            return Response(response_serializer.data, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
@parser_classes([MultiPartParser, FormParser])
def manage_pdfs(request):
    """Manage PDF documents"""
    if request.method == 'GET':
        pdfs = PDFDocument.objects.all()
        serializer = PDFDocumentSerializer(pdfs, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = PDFDocumentSerializer(data=request.data)
        if serializer.is_valid():
            pdf_document = serializer.save()
            
            # Process PDF and create knowledge base
            qna_service = QnAService()
            qna_service.process_pdf_document(pdf_document)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
@parser_classes([MultiPartParser, FormParser])
def manage_images(request):
    """Manage QnA images"""
    if request.method == 'GET':
        images = QnAImage.objects.all()
        serializer = QnAImageSerializer(images, many=True, context={'request': request})
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = QnAImageSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_conversations(request, session_id=None):
    """Get conversation history"""
    if session_id:
        conversations = QnAConversation.objects.filter(session_id=session_id)
    else:
        conversations = QnAConversation.objects.all()
    
    serializer = QnAConversationSerializer(conversations, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_image_by_name(request, image_name):
    """Get specific image by name"""
    try:
        image = QnAImage.objects.get(name=image_name)
        serializer = QnAImageSerializer(image, context={'request': request})
        return Response(serializer.data)
    except QnAImage.DoesNotExist:
        return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)


def qna_interface(request):
    """Render the QnA interface"""
    return render(request, 'qna_system/qna_interface.html')


def admin_interface(request):
    """Render the admin interface for managing PDFs and images"""
    return render(request, 'qna_system/admin_interface.html')


def test_view(request):
    """Simple test view for debugging"""
    return render(request, 'test_frontend.html')
