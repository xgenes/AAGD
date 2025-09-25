from django.core.management.base import BaseCommand
from django.conf import settings
import os
from qna_system.models import PDFDocument, KnowledgeBase
from qna_system.services import QnAService


class Command(BaseCommand):
    help = 'Process existing PDFs in media/qna_pdfs folder and add them to the database'

    def handle(self, *args, **options):
        pdf_folder = os.path.join(settings.MEDIA_ROOT, 'qna_pdfs')
        
        if not os.path.exists(pdf_folder):
            self.stdout.write(self.style.ERROR(f'PDF folder not found: {pdf_folder}'))
            return
        
        pdf_files = [f for f in os.listdir(pdf_folder) if f.lower().endswith('.pdf')]
        
        if not pdf_files:
            self.stdout.write(self.style.WARNING('No PDF files found in media/qna_pdfs folder'))
            return
        
        self.stdout.write(f'Found {len(pdf_files)} PDF files')
        
        qna_service = QnAService()
        
        for pdf_file in pdf_files:
            pdf_path = os.path.join(pdf_folder, pdf_file)
            
            # Check if PDF already exists in database
            if PDFDocument.objects.filter(title=pdf_file).exists():
                self.stdout.write(f'PDF {pdf_file} already exists in database, skipping...')
                continue
            
            try:
                # Create PDF document record
                with open(pdf_path, 'rb') as f:
                    pdf_doc = PDFDocument.objects.create(
                        title=pdf_file,
                        file=f'qna_pdfs/{pdf_file}'
                    )
                
                self.stdout.write(f'Created PDF record: {pdf_file}')
                
                # Process PDF and create knowledge base
                qna_service.process_pdf_document(pdf_doc)
                
                # Count knowledge chunks created
                chunk_count = KnowledgeBase.objects.filter(source_pdf=pdf_doc).count()
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully processed {pdf_file} - created {chunk_count} knowledge chunks')
                )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error processing {pdf_file}: {str(e)}')
                )
        
        # Final summary
        total_pdfs = PDFDocument.objects.count()
        total_chunks = KnowledgeBase.objects.count()
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nProcessing complete! Total PDFs: {total_pdfs}, Total knowledge chunks: {total_chunks}'
            )
        )
