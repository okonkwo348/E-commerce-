from django.urls import path
from .views import CustomUserViewSet

urlpatterns = [path('', CustomUserViewSet.as_view(), name='user-list')]
