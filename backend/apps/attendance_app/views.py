from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count
from datetime import datetime, date
import csv
from io import StringIO
from django.http import HttpResponse
from .models import Attendance
from .serializers import AttendanceSerializer, BulkAttendanceSerializer, AttendanceReportSerializer
from apps.auth_app.models import Class, StudentClass

class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filter attendance based on user role"""
        user = self.request.user
        if user.role == 'teacher':
            return Attendance.objects.filter(class_obj__teacher=user)
        elif user.role == 'student':
            return Attendance.objects.filter(student=user)
        return Attendance.objects.none()
    
    @action(detail=False, methods=['post'])
    def mark_bulk(self, request):
        """Mark attendance for multiple students"""
        if request.user.role != 'teacher':
            return Response({"error": "Only teachers can mark attendance"}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = BulkAttendanceSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        class_id = serializer.validated_data['class_id']
        attendance_date = serializer.validated_data['date']
        attendances_data = serializer.validated_data['attendances']
        
        # Verify teacher owns this class
        class_obj = get_object_or_404(Class, id=class_id, teacher=request.user)
        
        created_count = 0
        errors = []
        
        for attendance_data in attendances_data:
            student_id = attendance_data.get('student_id')
            status_value = attendance_data.get('status')
            
            if not student_id or not status_value:
                errors.append(f"Missing student_id or status: {attendance_data}")
                continue
            
            if status_value not in ['present', 'absent']:
                errors.append(f"Invalid status '{status_value}' for student {student_id}")
                continue
            
            try:
                obj, created = Attendance.objects.update_or_create(
                    student_id=student_id,
                    class_obj=class_obj,
                    date=attendance_date,
                    defaults={'status': status_value}
                )
                if created:
                    created_count += 1
            except Exception as e:
                errors.append(f"Error for student {student_id}: {str(e)}")
        
        return Response({
            "message": f"Marked {created_count} attendances",
            "errors": errors if errors else None
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def daily(self, request):
        """Get attendance for a specific date"""
        date_str = request.query_params.get('date')
        class_id = request.query_params.get('class_id')
        
        if not date_str:
            return Response({"error": "date parameter required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            attendance_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response({"error": "Invalid date format. Use YYYY-MM-DD"}, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(date=attendance_date)
        
        if class_id:
            if request.user.role == 'teacher':
                queryset = queryset.filter(class_obj_id=class_id, class_obj__teacher=request.user)
            else:
                queryset = queryset.filter(class_obj_id=class_id)
        
        serializer = AttendanceSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def monthly(self, request):
        """Get monthly attendance summary"""
        month = request.query_params.get('month')  # YYYY-MM format
        year = request.query_params.get('year')
        
        if not month or not year:
            return Response({"error": "month and year parameters required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            month = int(month)
            year = int(year)
        except ValueError:
            return Response({"error": "Invalid month/year format"}, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(date__month=month, date__year=year)
        serializer = AttendanceSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def report(self, request):
        """Get attendance percentage report for student"""
        if request.user.role != 'student':
            student_id = request.query_params.get('student_id')
            if not student_id:
                return Response({"error": "student_id required"}, status=status.HTTP_400_BAD_REQUEST)
        else:
            student_id = request.user.id
        
        attendances = Attendance.objects.filter(student_id=student_id)
        
        if not attendances.exists():
            return Response({"error": "No attendance records found"}, status=status.HTTP_404_NOT_FOUND)
        
        total = attendances.count()
        present = attendances.filter(status='present').count()
        absent = total - present
        percentage = (present / total * 100) if total > 0 else 0
        
        return Response({
            'student_id': student_id,
            'student_name': attendances.first().student.get_full_name(),
            'total_days': total,
            'present_days': present,
            'absent_days': absent,
            'percentage': round(percentage, 2)
        })
    
    @action(detail=False, methods=['get'])
    def export_csv(self, request):
        """Export attendance as CSV"""
        if request.user.role != 'teacher':
            return Response({"error": "Only teachers can export"}, status=status.HTTP_403_FORBIDDEN)
        
        class_id = request.query_params.get('class_id')
        if not class_id:
            return Response({"error": "class_id required"}, status=status.HTTP_400_BAD_REQUEST)
        
        class_obj = get_object_or_404(Class, id=class_id, teacher=request.user)
        attendances = Attendance.objects.filter(class_obj=class_obj).order_by('date', 'student')
        
        # Create CSV
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['Date', 'Student Name', 'Status'])
        
        for attendance in attendances:
            writer.writerow([
                attendance.date,
                attendance.student.get_full_name(),
                attendance.status
            ])
        
        response = HttpResponse(output.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="attendance_{class_id}_{date.today()}.csv"'
        return response
