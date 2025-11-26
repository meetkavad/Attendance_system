from django.contrib import admin
from .models import Attendance

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'class_obj', 'date', 'status', 'created_at']
    list_filter = ['status', 'date', 'class_obj']
    search_fields = ['student__username', 'student__email']
    date_hierarchy = 'date'
