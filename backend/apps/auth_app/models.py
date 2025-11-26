from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('teacher', 'Teacher'),
        ('student', 'Student'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    
    class Meta:
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"


class Class(models.Model):
    name = models.CharField(max_length=50, unique=True)  # e.g., "Class 10-A"
    teacher = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='classes', limit_choices_to={'role': 'teacher'})
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Classes"
    
    def __str__(self):
        return self.name


class StudentClass(models.Model):
    """Through model for many-to-many relationship between students and classes"""
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='student_classes', limit_choices_to={'role': 'student'})
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='students')
    enrollment_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('student', 'class_obj')
    
    def __str__(self):
        return f"{self.student.get_full_name()} - {self.class_obj.name}"
