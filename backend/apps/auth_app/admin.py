from django.contrib import admin
from .models import CustomUser, Class, StudentClass

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'first_name', 'last_name']
    list_filter = ['role', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'teacher', 'created_at']
    search_fields = ['name']

@admin.register(StudentClass)
class StudentClassAdmin(admin.ModelAdmin):
    list_display = ['student', 'class_obj', 'enrollment_date']
    search_fields = ['student__username', 'class_obj__name']
