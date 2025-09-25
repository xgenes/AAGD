from django.urls import path
from . import views

urlpatterns = [
    # QnA Interface
    path('', views.qna_interface, name='qna_interface'),
    path('admin-interface/', views.admin_interface, name='admin_interface'),
    path('test/', views.test_view, name='test_view'),
    
    # API Endpoints
    path('api/ask/', views.ask_question, name='ask_question'),
    path('api/pdfs/', views.manage_pdfs, name='manage_pdfs'),
    path('api/images/', views.manage_images, name='manage_images'),
    path('api/conversations/', views.get_conversations, name='get_conversations'),
    path('api/conversations/<str:session_id>/', views.get_conversations, name='get_conversations_by_session'),
    path('api/images/<str:image_name>/', views.get_image_by_name, name='get_image_by_name'),
]
