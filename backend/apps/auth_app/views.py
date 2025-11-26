from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import get_user_model
from .models import Class, StudentClass
from .serializers import UserSerializer, UserRegistrationSerializer, ClassSerializer, StudentClassSerializer

User = get_user_model()

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Register a new user"""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user info"""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class ClassViewSet(viewsets.ModelViewSet):
    queryset = Class.objects.all()
    serializer_class = ClassSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter classes by user role"""
        user = self.request.user
        if user.role == 'teacher':
            return Class.objects.filter(teacher=user)
        elif user.role == 'student':
            return Class.objects.filter(students__student=user).distinct()
        return Class.objects.none()


class StudentClassViewSet(viewsets.ModelViewSet):
    queryset = StudentClass.objects.all()
    serializer_class = StudentClassSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def class_students(self, request):
        """Get all students in a class (teacher only)"""
        class_id = request.query_params.get('class_id')
        if not class_id:
            return Response({"error": "class_id required"}, status=status.HTTP_400_BAD_REQUEST)
        
        if request.user.role != 'teacher':
            return Response({"error": "Only teachers can view"}, status=status.HTTP_403_FORBIDDEN)
        
        students = StudentClass.objects.filter(class_obj_id=class_id, class_obj__teacher=request.user)
        serializer = StudentClassSerializer(students, many=True)
        return Response(serializer.data)
