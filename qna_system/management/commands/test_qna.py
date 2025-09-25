from django.core.management.base import BaseCommand
from qna_system.services import QnAService


class Command(BaseCommand):
    help = 'Test the QnA system with sample questions'

    def add_arguments(self, parser):
        parser.add_argument(
            '--question',
            type=str,
            default='What is MF and how can I add MF transaction to system?',
            help='Question to test'
        )

    def handle(self, *args, **options):
        question = options['question']
        
        self.stdout.write(f"Testing QnA system with question: {question}")
        self.stdout.write("=" * 60)
        
        try:
            qna_service = QnAService()
            result = qna_service.generate_answer(question)
            
            self.stdout.write("Answer:")
            self.stdout.write(result['answer'])
            
            if result['image_path']:
                self.stdout.write(f"\nImage Path: {result['image_path']}")
            else:
                self.stdout.write("\nNo relevant image found.")
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error: {str(e)}')
            )
            self.stdout.write(
                "Make sure you have set up your Google AI API key in .env file"
            )
