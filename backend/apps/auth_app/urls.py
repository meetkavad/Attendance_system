from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, ClassViewSet, StudentClassViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'classes', ClassViewSet, basename='class')
router.register(r'student-classes', StudentClassViewSet, basename='student-class')

urlpatterns = [
    path('', include(router.urls)),
]
