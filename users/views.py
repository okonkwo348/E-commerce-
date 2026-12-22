from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAdminUser
from .models import CustomUser
from .serializers import UserSerializer


class CustomUserViewSet(ListAPIView):
    queryset = CustomUser.objects.all().order_by('id')
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]
