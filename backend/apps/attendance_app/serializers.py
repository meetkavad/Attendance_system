from rest_framework import serializers
from .models import Attendance

class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    class_name = serializers.CharField(source='class_obj.name', read_only=True)
    
    class Meta:
        model = Attendance
        fields = ['id', 'student', 'student_name', 'class_obj', 'class_name', 'date', 'status', 'created_at']


class BulkAttendanceSerializer(serializers.Serializer):
    """Serializer for marking multiple attendances at once"""
    class_id = serializers.IntegerField()
    date = serializers.DateField()
    attendances = serializers.ListField(
        child=serializers.DictField()
    )


class AttendanceReportSerializer(serializers.Serializer):
    """Serializer for attendance reports"""
    student_id = serializers.IntegerField()
    student_name = serializers.CharField()
    total_days = serializers.IntegerField()
    present_days = serializers.IntegerField()
    absent_days = serializers.IntegerField()
    percentage = serializers.FloatField()
