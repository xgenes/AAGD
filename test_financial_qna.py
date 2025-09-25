#!/usr/bin/env python3
"""
Test script for the Financial QnA system
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'asset_vantage.settings')
django.setup()

from qna_system.services import QnAService

def test_question_analysis():
    """Test the question analysis functionality"""
    print("Testing Question Analysis...")
    print("=" * 50)
    
    qna_service = QnAService()
    
    test_questions = [
        "How can I add a Mutual Fund?",
        "What is Fixed Income?",
        "How to delete a Real Estate investment?",
        "Show me how to edit Direct Equity",
        "List all my Mutual Funds",
        "What are the benefits of Real Estate investment?"
    ]
    
    for question in test_questions:
        concept, action = qna_service.analyze_question(question)
        image_path = qna_service.get_image_path(concept, action)
        
        print(f"Question: {question}")
        print(f"Concept: {concept}")
        print(f"Action: {action}")
        print(f"Image Path: {image_path}")
        print("-" * 30)

def test_image_mapping():
    """Test the image mapping functionality"""
    print("\nTesting Image Mapping...")
    print("=" * 50)
    
    qna_service = QnAService()
    
    test_cases = [
        ("mf", "add"),
        ("fi", "delete"),
        ("re", "edit"),
        ("de", "list"),
        ("mf", "view"),
        ("invalid", "action"),
        ("mf", "invalid")
    ]
    
    for concept, action in test_cases:
        image_path = qna_service.get_image_path(concept, action)
        print(f"Concept: {concept}, Action: {action} -> Image: {image_path}")

def test_response_format():
    """Test the response format"""
    print("\nTesting Response Format...")
    print("=" * 50)
    
    qna_service = QnAService()
    
    # Test with a simple question
    question = "How can I add a Mutual Fund?"
    result = qna_service.generate_answer(question, allow_external_answers=True)
    
    print(f"Question: {question}")
    print(f"Response Format:")
    print(f"  Answer: {result['answer'][:100]}...")
    print(f"  Image: {result['image']}")
    print(f"  Source: {result['source']}")
    
    # Verify the response has the correct structure
    required_keys = ['answer', 'image', 'source']
    for key in required_keys:
        if key in result:
            print(f"  ✓ {key} key present")
        else:
            print(f"  ✗ {key} key missing")

if __name__ == "__main__":
    print("Financial QnA System Test")
    print("=" * 50)
    
    try:
        test_question_analysis()
        test_image_mapping()
        test_response_format()
        print("\n✓ All tests completed successfully!")
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
