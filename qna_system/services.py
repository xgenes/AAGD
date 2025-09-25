import os
import json
import google.generativeai as genai
from django.conf import settings
from django.core.files.storage import default_storage
from .models import QnAImage, KnowledgeBase, PDFDocument, QnAConversation
import PyPDF2
import io
import re


class QnAService:
    """Service class for handling QnA operations"""
    
    def __init__(self):
        # Configure Google AI
        genai.configure(api_key=settings.GOOGLE_AI_API_KEY)
        # Use higher temperature for more creative and varied responses
        self.model = genai.GenerativeModel(
            settings.GOOGLE_AI_MODEL,
            generation_config=genai.types.GenerationConfig(
                temperature=0.8,  # Higher temperature for creativity
                top_p=0.9,        # Nucleus sampling for variety
                top_k=40          # Top-k sampling for diversity
            )
        )
        
        # Load image mapping configuration
        self.image_mapping = self.load_image_mapping()
    
    def load_image_mapping(self):
        """Load image mapping from JSON file"""
        try:
            mapping_file = os.path.join(os.path.dirname(__file__), 'image_mapping.json')
            with open(mapping_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading image mapping: {e}")
            return {}
    
    def analyze_question(self, question):
        """Analyze question to identify concept and action"""
        question_lower = question.lower()
        
        # Define concept keywords (order matters - more specific first)
        concept_keywords = {
            'mf': ['mutual fund', 'mf', 'mutual funds'],
            'fi': ['fixed income', 'fi', 'fixed income securities', 'bonds'],
            're': ['real estate', 're', 'property', 'properties'],
            'de': ['direct equity', 'de', 'equity', 'stocks', 'shares']
        }
        
        # Define action keywords
        action_keywords = {
            'add': ['add', 'create', 'new', 'insert', 'register'],
            'delete': ['delete', 'remove', 'cancel', 'eliminate'],
            'edit': ['edit', 'update', 'modify', 'change', 'alter'],
            'list': ['list', 'show', 'display', 'view all', 'see all'],
            'view': ['view', 'see', 'show', 'display', 'check']
        }
        
        # Find concept (check for exact matches first, then partial)
        detected_concept = None
        
        # First pass: check for exact phrase matches
        for concept, keywords in concept_keywords.items():
            for keyword in keywords:
                if keyword in question_lower:
                    detected_concept = concept
                    break
            if detected_concept:
                break
        
        # If no exact match found, try more specific matching
        if not detected_concept:
            if 'direct equity' in question_lower:
                detected_concept = 'de'
            elif 'real estate' in question_lower:
                detected_concept = 're'
            elif 'mutual fund' in question_lower:
                detected_concept = 'mf'
            elif 'fixed income' in question_lower:
                detected_concept = 'fi'
        
        # Find action
        detected_action = None
        for action, keywords in action_keywords.items():
            for keyword in keywords:
                if keyword in question_lower:
                    detected_action = action
                    break
            if detected_action:
                break
        
        return detected_concept, detected_action
    
    def get_image_path(self, concept, action):
        """Get image path based on concept and action"""
        if not concept or not action:
            return None
        
        try:
            return self.image_mapping.get(concept, {}).get(action)
        except Exception as e:
            print(f"Error getting image path: {e}")
            return None
        
    def extract_text_from_pdf(self, pdf_file):
        """Extract text from uploaded PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""
    
    def process_pdf_document(self, pdf_document):
        """Process PDF document and create knowledge base chunks"""
        # Extract text from PDF
        text = self.extract_text_from_pdf(pdf_document.file)
        
        # Clean and preprocess text
        text = self.clean_text(text)
        
        # Split text into meaningful chunks (by paragraphs or sections)
        chunks = self.create_smart_chunks(text)
        
        # Save chunks to knowledge base
        for i, chunk in enumerate(chunks):
            if chunk.strip():  # Only save non-empty chunks
                KnowledgeBase.objects.create(
                    source_pdf=pdf_document,
                    content_chunk=chunk,
                    chunk_index=i
                )
        
        # Update PDF document with extracted text
        pdf_document.content_text = text
        pdf_document.save()
    
    def clean_text(self, text):
        """Clean and preprocess extracted text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep important ones
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)\[\]\{\}]', ' ', text)
        return text.strip()
    
    def create_smart_chunks(self, text, max_chunk_size=1500):
        """Create intelligent chunks based on content structure"""
        # Split by paragraphs first
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        
        for paragraph in paragraphs:
            if len(current_chunk) + len(paragraph) <= max_chunk_size:
                current_chunk += paragraph + "\n\n"
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                current_chunk = paragraph + "\n\n"
        
        # Add the last chunk
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def get_relevant_knowledge(self, question, max_chunks=8):
        """Get relevant knowledge chunks based on question using semantic search"""
        # Simple keyword-based search for now
        question_keywords = self.extract_keywords(question.lower())
        
        all_chunks = KnowledgeBase.objects.all()
        relevant_chunks = []
        
        for chunk in all_chunks:
            chunk_text = chunk.content_chunk.lower()
            relevance_score = 0
            
            # Calculate relevance based on keyword matches
            for keyword in question_keywords:
                if keyword in chunk_text:
                    relevance_score += 1
            
            if relevance_score > 0:
                relevant_chunks.append((chunk, relevance_score))
        
        # Sort by relevance and take top chunks
        relevant_chunks.sort(key=lambda x: x[1], reverse=True)
        top_chunks = relevant_chunks[:max_chunks]
        
        if not top_chunks:
            return ""
        
        return "\n\n---\n\n".join([chunk[0].content_chunk for chunk in top_chunks])
    
    def extract_keywords(self, text):
        """Extract meaningful keywords from text"""
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
        
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        return list(set(keywords))  # Remove duplicates
    
    def is_question_covered_by_pdfs(self, question, knowledge):
        """Check if the question can be answered from PDF content"""
        if not knowledge.strip():
            return False
        
        # Simple heuristic: if we have substantial knowledge, assume question is covered
        return len(knowledge) > 100
    
    def find_relevant_image(self, question, answer):
        """Find relevant image based on question analysis using JSON mapping"""
        # Analyze question to get concept and action
        concept, action = self.analyze_question(question)
        
        # Get image path from JSON mapping
        image_path = self.get_image_path(concept, action)
        
        # If image path exists, check if file actually exists
        if image_path:
            full_path = os.path.join(settings.MEDIA_ROOT, image_path.replace('media/', ''))
            if os.path.exists(full_path):
                return f"/{image_path}"
        
        return None
    
    def get_conversation_history(self, session_id):
        """Get conversation history for a session"""
        try:
            conversations = QnAConversation.objects.filter(
                session_id=session_id
            ).order_by('created_at')[:10]  # Last 10 conversations
            return list(conversations)
        except Exception as e:
            print(f"Error getting conversation history: {e}")
            return []
    
    def generate_answer(self, question, session_id=None, allow_external_answers=False):
        """Generate answer using only PDF knowledge base"""
        try:
            # Get relevant knowledge from PDFs
            knowledge = self.get_relevant_knowledge(question)
            
            # Get conversation history for context
            conversation_history = self.get_conversation_history(session_id) if session_id else []
            
            # Check if question can be answered from PDFs
            if not self.is_question_covered_by_pdfs(question, knowledge):
                if allow_external_answers:
                    # If external answers are allowed, use Google AI as fallback
                    return self.generate_external_answer(question, session_id)
                else:
                    # Only answer from PDFs
                    return {
                        'answer': "I'm sorry, but I can only answer questions based on the documents in my knowledge base. Your question doesn't seem to be covered by the available PDF documents. Please ask questions related to the uploaded documents, or contact support for assistance with other topics.",
                        'image': None,  # Changed from 'image_path' to 'image' to match specification
                        'source': 'pdf_only'
                    }
            
            # Create system prompt for PDF-based answers
            system_prompt = f"""You are an intelligent and helpful AI assistant for Asset Vantage, a financial investment platform. 
            
            You have access to the following knowledge base extracted from PDF documents:
            
            {knowledge}
            
            IMPORTANT INSTRUCTIONS:
            1. UNDERSTAND the content from the knowledge base thoroughly - don't just copy-paste
            2. Provide explanations in your OWN WORDS based on the understanding
            3. Use DIFFERENT TONE and WORDING each time - be creative and engaging
            4. Keep answers BALANCED - not too short, not too long
            5. When explaining processes, mention that relevant screenshots are available to guide users
            6. Be conversational and helpful, like a knowledgeable financial advisor
            7. Consider the conversation context to provide personalized responses
            
            RESPONSE LENGTH GUIDELINES:
            - MINIMUM: At least 5-6 lines for any answer
            - MAXIMUM: Don't exceed 10-12 lines unless the topic is very complex
            - BALANCE: Match explanation length to topic complexity
            - FOCUS: Answer the specific question asked, don't go off-topic
            
            RESPONSE STYLE:
            - Start with a clear, engaging introduction (1-2 lines)
            - Provide focused explanation (3-6 lines)
            - Mention screenshot availability for visual guidance
            - Keep it concise but informative
            - Vary your language and approach based on conversation context
            
            Remember: Provide helpful, focused answers that directly address the user's question without unnecessary elaboration."""
            
            # Prepare conversation context
            conversation_context = ""
            if conversation_history:
                conversation_context = "\n\nCONVERSATION CONTEXT:\n"
                for conv in conversation_history[-3:]:  # Last 3 conversations
                    conversation_context += f"User: {conv.question}\nAssistant: {conv.answer}\n\n"
            
            # Generate response using Google AI with PDF knowledge and conversation context
            response = self.model.generate_content([
                system_prompt + conversation_context,
                question
            ])
            
            answer = response.text
            
            # Find relevant image
            image_path = self.find_relevant_image(question, answer)
            
            # Save conversation
            if session_id:
                QnAConversation.objects.create(
                    session_id=session_id,
                    question=question,
                    answer=answer,
                    image_path=image_path
                )
            
            return {
                'answer': answer,
                'image': image_path,  # Changed from 'image_path' to 'image' to match specification
                'source': 'pdf'
            }
            
        except Exception as e:
            print(f"Error generating answer: {e}")
            return {
                'answer': "I'm sorry, I encountered an error while processing your question. Please try again.",
                'image': None,  # Changed from 'image_path' to 'image' to match specification
                'source': 'error'
            }
    
    def generate_external_answer(self, question, session_id=None):
        """Generate answer using external knowledge (Google AI) as fallback"""
        try:
            # Create system prompt for external questions
            system_prompt = """You are an intelligent and knowledgeable AI assistant for Asset Vantage, a financial investment platform. 

            This question is outside the scope of our specific platform documentation, but I'll provide helpful general information about financial concepts and investment topics.

            IMPORTANT INSTRUCTIONS:
            1. Provide FOCUSED and EDUCATIONAL explanations
            2. Use DIFFERENT TONE and WORDING each time - be creative and engaging
            3. Include practical examples when helpful
            4. Be conversational and helpful, like a knowledgeable financial advisor
            5. Always mention that for platform-specific features, users should refer to our documentation
            
            RESPONSE LENGTH GUIDELINES:
            - MINIMUM: At least 5-6 lines for any answer
            - MAXIMUM: Don't exceed 10-12 lines unless the topic is very complex
            - BALANCE: Match explanation length to topic complexity
            - FOCUS: Answer the specific question asked, don't go off-topic
            
            RESPONSE STYLE:
            - Start with a clear, engaging introduction (1-2 lines)
            - Provide focused explanation (3-6 lines)
            - Keep it concise but informative
            - Be encouraging and supportive
            
            Note: This answer provides general financial information and may not reflect Asset Vantage's specific platform features."""
            
            # Generate response using Google AI
            response = self.model.generate_content([
                system_prompt,
                question
            ])
            
            answer = response.text
            
            # Save conversation
            if session_id:
                QnAConversation.objects.create(
                    session_id=session_id,
                    question=question,
                    answer=answer,
                    image_path=None
                )
            
            return {
                'answer': answer,
                'image': None,  # Changed from 'image_path' to 'image' to match specification
                'source': 'external'
            }
            
        except Exception as e:
            print(f"Error generating external answer: {e}")
            return {
                'answer': "I'm sorry, I couldn't process your question at the moment. Please try again.",
                'image': None,  # Changed from 'image_path' to 'image' to match specification
                'source': 'error'
            }


class ImageManagementService:
    """Service for managing QnA images"""
    
    @staticmethod
    def upload_image(name, description, image_file):
        """Upload and save QnA image"""
        try:
            qna_image = QnAImage.objects.create(
                name=name,
                description=description,
                image=image_file
            )
            return qna_image
        except Exception as e:
            print(f"Error uploading image: {e}")
            return None
    
    @staticmethod
    def get_image_by_name(name):
        """Get image by name"""
        try:
            return QnAImage.objects.get(name=name)
        except QnAImage.DoesNotExist:
            return None
    
    @staticmethod
    def list_all_images():
        """List all available images"""
        return QnAImage.objects.all()

