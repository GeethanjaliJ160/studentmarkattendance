from django.urls import path
from ai_features import views

urlpatterns = [
    path('chat/', views.chatbot_api, name='chatbot_api'),
]
