"""
Django REST Framework Views for Employee Management System
"""

from rest_framework import generics, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg
from django.http import HttpResponse
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
import csv
import logging

from .models import Department, Employee, Salary, Attendance, Performance
from .serializers import (
    DepartmentSerializer, DepartmentSummarySerializer,
    EmployeeSerializer, EmployeeSummarySerializer, EmployeeDetailSerializer,
    EmployeeCreateUpdateSerializer, SalarySerializer, AttendanceSerializer,
    PerformanceSerializer
)
from .filters import EmployeeFilter, AttendanceFilter, PerformanceFilter

logger = logging.getLogger(__name__)


class DepartmentListCreateView(generics.ListCreateAPIView):
    """
    List all departments or create a new department
    """
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'location']
    search_fields = ['name', 'description', 'location']
    ordering_fields = ['name', 'established_date', 'budget']
    ordering = ['name']

    @swagger_auto_schema(
        operation_description="Get list of all departments with filtering and search capabilities",
        responses={200: DepartmentSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new department",
        request_body=DepartmentSerializer,
        responses={201: DepartmentSerializer}
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a department
    """
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    @swagger_auto_schema(
        operation_description="Get department details by ID",
        responses={200: DepartmentSerializer}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update department by ID",
        request_body=DepartmentSerializer,
        responses={200: DepartmentSerializer}
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update department by ID",
        request_body=DepartmentSerializer,
        responses={200: DepartmentSerializer}
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)


class EmployeeListCreateView(generics.ListCreateAPIView):
    """
    List all employees or create a new employee
    """
    queryset = Employee.objects.select_related('department', 'manager').all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = EmployeeFilter
    search_fields = ['employee_id', 'first_name', 'last_name', 'email', 'position']
    ordering_fields = ['employee_id', 'first_name', 'last_name', 'hire_date', 'department__name']
    ordering = ['employee_id']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return EmployeeCreateUpdateSerializer
        return EmployeeSerializer

    @swagger_auto_schema(
        operation_description="Get list of all employees with comprehensive filtering and search",
        responses={200: EmployeeSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new employee",
        request_body=EmployeeCreateUpdateSerializer,
        responses={201: EmployeeSerializer}
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete an employee with detailed information
    """
    queryset = Employee.objects.select_related('department', 'manager').prefetch_related(
        'salaries', 'attendance_records', 'performance_reviews', 'subordinates'
    ).all()

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return EmployeeCreateUpdateSerializer
        return EmployeeDetailSerializer

    @swagger_auto_schema(
        operation_description="Get detailed employee information including related data",
        responses={200: EmployeeDetailSerializer}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update employee by ID",
        request_body=EmployeeCreateUpdateSerializer,
        responses={200: EmployeeDetailSerializer}
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update employee by ID",
        request_body=EmployeeCreateUpdateSerializer,
        responses={200: EmployeeDetailSerializer}
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)


class SalaryListCreateView(generics.ListCreateAPIView):
    """
    List all salary records or create a new salary record
    """
    queryset = Salary.objects.select_related('employee').all()
    serializer_class = SalarySerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['employee', 'currency', 'salary_type', 'bonus_eligible']
    ordering_fields = ['effective_date', 'amount']
    ordering = ['-effective_date']

    @swagger_auto_schema(
        operation_description="Get list of all salary records",
        responses={200: SalarySerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new salary record",
        request_body=SalarySerializer,
        responses={201: SalarySerializer}
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class AttendanceListCreateView(generics.ListCreateAPIView):
    """
    List all attendance records or create a new attendance record
    """
    queryset = Attendance.objects.select_related('employee', 'approved_by').all()
    serializer_class = AttendanceSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = AttendanceFilter
    ordering_fields = ['date', 'employee__employee_id']
    ordering = ['-date']

    @swagger_auto_schema(
        operation_description="Get list of all attendance records with filtering",
        responses={200: AttendanceSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new attendance record",
        request_body=AttendanceSerializer,
        responses={201: AttendanceSerializer}
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class PerformanceListCreateView(generics.ListCreateAPIView):
    """
    List all performance reviews or create a new performance review
    """
    queryset = Performance.objects.select_related('employee', 'reviewer').all()
    serializer_class = PerformanceSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = PerformanceFilter
    ordering_fields = ['review_period_end', 'overall_rating']
    ordering = ['-review_period_end']

    @swagger_auto_schema(
        operation_description="Get list of all performance reviews with filtering",
        responses={200: PerformanceSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new performance review",
        request_body=PerformanceSerializer,
        responses={201: PerformanceSerializer}
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


@swagger_auto_schema(
    method='get',
    operation_description="Export employee data to CSV format",
    manual_parameters=[
        openapi.Parameter('department', openapi.IN_QUERY, description="Filter by department ID", type=openapi.TYPE_INTEGER),
        openapi.Parameter('is_active', openapi.IN_QUERY, description="Filter by active status", type=openapi.TYPE_BOOLEAN),
    ],
    responses={200: "CSV file download"}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_employees_csv(request):
    """
    Export employee data to CSV format
    """
    try:
        # Get query parameters for filtering
        department_id = request.GET.get('department')
        is_active = request.GET.get('is_active')
        
        # Build queryset with filters
        queryset = Employee.objects.select_related('department', 'manager').all()
        
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        # Create HTTP response with CSV content type
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="employees.csv"'
        
        # Create CSV writer
        writer = csv.writer(response)
        
        # Write header row
        writer.writerow([
            'Employee ID', 'First Name', 'Last Name', 'Email', 'Phone',
            'Department', 'Position', 'Employment Status', 'Hire Date',
            'Is Active', 'Manager', 'Years of Service'
        ])
        
        # Write data rows
        for employee in queryset:
            writer.writerow([
                employee.employee_id,
                employee.first_name,
                employee.last_name,
                employee.email,
                employee.phone_number,
                employee.department.name,
                employee.position,
                employee.get_employment_status_display(),
                employee.hire_date,
                'Yes' if employee.is_active else 'No',
                employee.manager.full_name if employee.manager else 'N/A',
                employee.years_of_service
            ])
        
        logger.info(f"CSV export completed for {queryset.count()} employees")
        return response
        
    except Exception as e:
        logger.error(f"Error exporting employees to CSV: {str(e)}")
        return Response(
            {'error': 'Failed to export data'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@swagger_auto_schema(
    method='get',
    operation_description="Get employee statistics and summary",
    responses={200: openapi.Response(
        description="Employee statistics",
        examples={
            "application/json": {
                "total_employees": 100,
                "active_employees": 95,
                "departments_count": 8,
                "average_years_of_service": 3.5,
                "employment_status_breakdown": {
                    "FULL_TIME": 80,
                    "PART_TIME": 15,
                    "CONTRACT": 5
                },
                "department_breakdown": [
                    {"department": "Engineering", "count": 30},
                    {"department": "Sales", "count": 25}
                ]
            }
        }
    )}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def employee_statistics(request):
    """
    Get comprehensive employee statistics
    """
    try:
        # Basic counts
        total_employees = Employee.objects.count()
        active_employees = Employee.objects.filter(is_active=True).count()
        departments_count = Department.objects.filter(is_active=True).count()
        
        # Employment status breakdown
        employment_status_breakdown = {}
        for status_code, status_name in Employee.EMPLOYMENT_STATUS_CHOICES:
            count = Employee.objects.filter(employment_status=status_code, is_active=True).count()
            employment_status_breakdown[status_code] = count
        
        # Department breakdown
        department_breakdown = list(
            Department.objects.filter(is_active=True)
            .annotate(employee_count=Count('employees', filter=Q(employees__is_active=True)))
            .values('name', 'employee_count')
            .order_by('-employee_count')
        )
        
        # Calculate average years of service for active employees
        from django.db.models import Avg
        from datetime import date
        
        active_employees_qs = Employee.objects.filter(is_active=True)
        total_years = sum(emp.years_of_service for emp in active_employees_qs)
        avg_years_of_service = total_years / active_employees if active_employees > 0 else 0
        
        statistics = {
            'total_employees': total_employees,
            'active_employees': active_employees,
            'inactive_employees': total_employees - active_employees,
            'departments_count': departments_count,
            'average_years_of_service': round(avg_years_of_service, 2),
            'employment_status_breakdown': employment_status_breakdown,
            'department_breakdown': [
                {'department': dept['name'], 'count': dept['employee_count']}
                for dept in department_breakdown
            ]
        }
        
        logger.info("Employee statistics retrieved successfully")
        return Response(statistics, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error retrieving employee statistics: {str(e)}")
        return Response(
            {'error': 'Failed to retrieve statistics'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
