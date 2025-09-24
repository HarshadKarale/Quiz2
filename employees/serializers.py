"""
Django REST Framework Serializers for Employee Management System
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Department, Employee, Salary, Attendance, Performance


class DepartmentSerializer(serializers.ModelSerializer):
    """Serializer for Department model"""
    employee_count = serializers.ReadOnlyField()
    manager_name = serializers.CharField(source='manager.full_name', read_only=True)

    class Meta:
        model = Department
        fields = [
            'id', 'name', 'description', 'manager', 'manager_name', 
            'budget', 'location', 'established_date', 'is_active',
            'employee_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'employee_count']


class DepartmentSummarySerializer(serializers.ModelSerializer):
    """Lightweight serializer for Department summary"""
    employee_count = serializers.ReadOnlyField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'employee_count', 'is_active']


class SalarySerializer(serializers.ModelSerializer):
    """Serializer for Salary model"""
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)

    class Meta:
        model = Salary
        fields = [
            'id', 'employee', 'employee_name', 'amount', 'currency', 
            'salary_type', 'effective_date', 'end_date', 'bonus_eligible',
            'overtime_eligible', 'notes', 'created_at'
        ]
        read_only_fields = ['created_at']


class AttendanceSerializer(serializers.ModelSerializer):
    """Serializer for Attendance model"""
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.full_name', read_only=True)

    class Meta:
        model = Attendance
        fields = [
            'id', 'employee', 'employee_name', 'date', 'check_in_time',
            'check_out_time', 'status', 'hours_worked', 'overtime_hours',
            'notes', 'approved_by', 'approved_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class PerformanceSerializer(serializers.ModelSerializer):
    """Serializer for Performance model"""
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    reviewer_name = serializers.CharField(source='reviewer.full_name', read_only=True)
    average_rating = serializers.ReadOnlyField()

    class Meta:
        model = Performance
        fields = [
            'id', 'employee', 'employee_name', 'reviewer', 'reviewer_name',
            'review_period_start', 'review_period_end', 'review_type',
            'overall_rating', 'technical_skills', 'communication_skills',
            'teamwork', 'leadership', 'average_rating', 'goals_achieved',
            'areas_for_improvement', 'comments', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'average_rating']


class EmployeeSerializer(serializers.ModelSerializer):
    """Detailed serializer for Employee model"""
    full_name = serializers.ReadOnlyField()
    years_of_service = serializers.ReadOnlyField()
    department_name = serializers.CharField(source='department.name', read_only=True)
    manager_name = serializers.CharField(source='manager.full_name', read_only=True)
    
    # Related data counts
    salary_records_count = serializers.SerializerMethodField()
    attendance_records_count = serializers.SerializerMethodField()
    performance_reviews_count = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = [
            'id', 'employee_id', 'first_name', 'last_name', 'full_name',
            'email', 'phone_number', 'date_of_birth', 'gender', 'address',
            'department', 'department_name', 'position', 'employment_status',
            'hire_date', 'termination_date', 'is_active', 'manager', 'manager_name',
            'years_of_service', 'salary_records_count', 'attendance_records_count',
            'performance_reviews_count', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'created_at', 'updated_at', 'full_name', 'years_of_service',
            'salary_records_count', 'attendance_records_count', 'performance_reviews_count'
        ]

    def get_salary_records_count(self, obj):
        return obj.salaries.count()

    def get_attendance_records_count(self, obj):
        return obj.attendance_records.count()

    def get_performance_reviews_count(self, obj):
        return obj.performance_reviews.count()


class EmployeeSummarySerializer(serializers.ModelSerializer):
    """Lightweight serializer for Employee summary"""
    full_name = serializers.ReadOnlyField()
    department_name = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id', 'employee_id', 'full_name', 'email', 'department_name',
            'position', 'employment_status', 'is_active', 'hire_date'
        ]


class EmployeeDetailSerializer(serializers.ModelSerializer):
    """Comprehensive serializer with nested related data"""
    full_name = serializers.ReadOnlyField()
    years_of_service = serializers.ReadOnlyField()
    department_name = serializers.CharField(source='department.name', read_only=True)
    manager_name = serializers.CharField(source='manager.full_name', read_only=True)
    
    # Nested related data
    current_salary = serializers.SerializerMethodField()
    recent_attendance = serializers.SerializerMethodField()
    latest_performance = serializers.SerializerMethodField()
    subordinates = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = [
            'id', 'employee_id', 'first_name', 'last_name', 'full_name',
            'email', 'phone_number', 'date_of_birth', 'gender', 'address',
            'department', 'department_name', 'position', 'employment_status',
            'hire_date', 'termination_date', 'is_active', 'manager', 'manager_name',
            'years_of_service', 'current_salary', 'recent_attendance',
            'latest_performance', 'subordinates', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'created_at', 'updated_at', 'full_name', 'years_of_service',
            'current_salary', 'recent_attendance', 'latest_performance', 'subordinates'
        ]

    def get_current_salary(self, obj):
        current_salary = obj.salaries.filter(end_date__isnull=True).first()
        if current_salary:
            return SalarySerializer(current_salary).data
        return None

    def get_recent_attendance(self, obj):
        recent_attendance = obj.attendance_records.all()[:5]
        return AttendanceSerializer(recent_attendance, many=True).data

    def get_latest_performance(self, obj):
        latest_performance = obj.performance_reviews.first()
        if latest_performance:
            return PerformanceSerializer(latest_performance).data
        return None

    def get_subordinates(self, obj):
        subordinates = obj.subordinates.filter(is_active=True)
        return EmployeeSummarySerializer(subordinates, many=True).data


class EmployeeCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating employees"""
    
    class Meta:
        model = Employee
        fields = [
            'employee_id', 'first_name', 'last_name', 'email', 'phone_number',
            'date_of_birth', 'gender', 'address', 'department', 'position',
            'employment_status', 'hire_date', 'termination_date', 'is_active', 'manager'
        ]

    def validate_employee_id(self, value):
        """Ensure employee_id is unique"""
        if self.instance:
            # Update case - exclude current instance
            if Employee.objects.filter(employee_id=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Employee ID already exists.")
        else:
            # Create case
            if Employee.objects.filter(employee_id=value).exists():
                raise serializers.ValidationError("Employee ID already exists.")
        return value

    def validate_email(self, value):
        """Ensure email is unique"""
        if self.instance:
            # Update case - exclude current instance
            if Employee.objects.filter(email=value).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("Email already exists.")
        else:
            # Create case
            if Employee.objects.filter(email=value).exists():
                raise serializers.ValidationError("Email already exists.")
        return value

    def validate(self, data):
        """Cross-field validation"""
        if data.get('termination_date') and data.get('hire_date'):
            if data['termination_date'] < data['hire_date']:
                raise serializers.ValidationError("Termination date cannot be before hire date.")
        
        if data.get('manager') == self.instance:
            raise serializers.ValidationError("Employee cannot be their own manager.")
        
        return data
