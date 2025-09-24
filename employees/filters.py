"""
Django Filter classes for Employee Management System
"""

import django_filters
from django.db.models import Q
from .models import Employee, Attendance, Performance


class EmployeeFilter(django_filters.FilterSet):
    """Advanced filtering for Employee model"""
    
    # Text filters
    name = django_filters.CharFilter(method='filter_by_name', label='Name (First or Last)')
    employee_id = django_filters.CharFilter(lookup_expr='icontains')
    email = django_filters.CharFilter(lookup_expr='icontains')
    position = django_filters.CharFilter(lookup_expr='icontains')
    
    # Choice filters
    department = django_filters.NumberFilter(field_name='department__id')
    employment_status = django_filters.ChoiceFilter(choices=Employee.EMPLOYMENT_STATUS_CHOICES)
    gender = django_filters.ChoiceFilter(choices=Employee.GENDER_CHOICES)
    is_active = django_filters.BooleanFilter()
    
    # Date filters
    hire_date_from = django_filters.DateFilter(field_name='hire_date', lookup_expr='gte')
    hire_date_to = django_filters.DateFilter(field_name='hire_date', lookup_expr='lte')
    
    # Age filters
    age_min = django_filters.NumberFilter(method='filter_by_min_age')
    age_max = django_filters.NumberFilter(method='filter_by_max_age')
    
    # Years of service filters
    years_of_service_min = django_filters.NumberFilter(method='filter_by_min_years_service')
    years_of_service_max = django_filters.NumberFilter(method='filter_by_max_years_service')
    
    # Manager filter
    has_manager = django_filters.BooleanFilter(method='filter_has_manager')
    manager = django_filters.NumberFilter(field_name='manager__id')

    class Meta:
        model = Employee
        fields = [
            'name', 'employee_id', 'email', 'position', 'department',
            'employment_status', 'gender', 'is_active', 'hire_date_from',
            'hire_date_to', 'age_min', 'age_max', 'years_of_service_min',
            'years_of_service_max', 'has_manager', 'manager'
        ]

    def filter_by_name(self, queryset, name, value):
        """Filter by first name or last name"""
        return queryset.filter(
            Q(first_name__icontains=value) | Q(last_name__icontains=value)
        )

    def filter_by_min_age(self, queryset, name, value):
        """Filter employees with minimum age"""
        from datetime import date, timedelta
        max_birth_date = date.today() - timedelta(days=value * 365)
        return queryset.filter(date_of_birth__lte=max_birth_date)

    def filter_by_max_age(self, queryset, name, value):
        """Filter employees with maximum age"""
        from datetime import date, timedelta
        min_birth_date = date.today() - timedelta(days=value * 365)
        return queryset.filter(date_of_birth__gte=min_birth_date)

    def filter_by_min_years_service(self, queryset, name, value):
        """Filter employees with minimum years of service"""
        from datetime import date, timedelta
        max_hire_date = date.today() - timedelta(days=value * 365)
        return queryset.filter(hire_date__lte=max_hire_date)

    def filter_by_max_years_service(self, queryset, name, value):
        """Filter employees with maximum years of service"""
        from datetime import date, timedelta
        min_hire_date = date.today() - timedelta(days=value * 365)
        return queryset.filter(hire_date__gte=min_hire_date)

    def filter_has_manager(self, queryset, name, value):
        """Filter employees based on whether they have a manager"""
        if value:
            return queryset.filter(manager__isnull=False)
        else:
            return queryset.filter(manager__isnull=True)


class AttendanceFilter(django_filters.FilterSet):
    """Advanced filtering for Attendance model"""
    
    # Employee filters
    employee = django_filters.NumberFilter(field_name='employee__id')
    employee_name = django_filters.CharFilter(method='filter_by_employee_name')
    employee_id = django_filters.CharFilter(field_name='employee__employee_id', lookup_expr='icontains')
    department = django_filters.NumberFilter(field_name='employee__department__id')
    
    # Date filters
    date_from = django_filters.DateFilter(field_name='date', lookup_expr='gte')
    date_to = django_filters.DateFilter(field_name='date', lookup_expr='lte')
    month = django_filters.NumberFilter(field_name='date__month')
    year = django_filters.NumberFilter(field_name='date__year')
    
    # Status filters
    status = django_filters.ChoiceFilter(choices=Attendance.STATUS_CHOICES)
    
    # Hours filters
    hours_worked_min = django_filters.NumberFilter(field_name='hours_worked', lookup_expr='gte')
    hours_worked_max = django_filters.NumberFilter(field_name='hours_worked', lookup_expr='lte')
    has_overtime = django_filters.BooleanFilter(method='filter_has_overtime')
    
    # Approval filters
    is_approved = django_filters.BooleanFilter(method='filter_is_approved')
    approved_by = django_filters.NumberFilter(field_name='approved_by__id')

    class Meta:
        model = Attendance
        fields = [
            'employee', 'employee_name', 'employee_id', 'department',
            'date_from', 'date_to', 'month', 'year', 'status',
            'hours_worked_min', 'hours_worked_max', 'has_overtime',
            'is_approved', 'approved_by'
        ]

    def filter_by_employee_name(self, queryset, name, value):
        """Filter by employee first name or last name"""
        return queryset.filter(
            Q(employee__first_name__icontains=value) | 
            Q(employee__last_name__icontains=value)
        )

    def filter_has_overtime(self, queryset, name, value):
        """Filter records with overtime hours"""
        if value:
            return queryset.filter(overtime_hours__gt=0)
        else:
            return queryset.filter(overtime_hours=0)

    def filter_is_approved(self, queryset, name, value):
        """Filter approved/unapproved records"""
        if value:
            return queryset.filter(approved_by__isnull=False)
        else:
            return queryset.filter(approved_by__isnull=True)


class PerformanceFilter(django_filters.FilterSet):
    """Advanced filtering for Performance model"""
    
    # Employee filters
    employee = django_filters.NumberFilter(field_name='employee__id')
    employee_name = django_filters.CharFilter(method='filter_by_employee_name')
    employee_id = django_filters.CharFilter(field_name='employee__employee_id', lookup_expr='icontains')
    department = django_filters.NumberFilter(field_name='employee__department__id')
    
    # Reviewer filters
    reviewer = django_filters.NumberFilter(field_name='reviewer__id')
    reviewer_name = django_filters.CharFilter(method='filter_by_reviewer_name')
    
    # Date filters
    review_year = django_filters.NumberFilter(field_name='review_period_end__year')
    review_period_start_from = django_filters.DateFilter(field_name='review_period_start', lookup_expr='gte')
    review_period_start_to = django_filters.DateFilter(field_name='review_period_start', lookup_expr='lte')
    review_period_end_from = django_filters.DateFilter(field_name='review_period_end', lookup_expr='gte')
    review_period_end_to = django_filters.DateFilter(field_name='review_period_end', lookup_expr='lte')
    
    # Review type filter
    review_type = django_filters.ChoiceFilter(choices=Performance.REVIEW_TYPE_CHOICES)
    
    # Rating filters
    overall_rating = django_filters.ChoiceFilter(choices=Performance.RATING_CHOICES)
    overall_rating_min = django_filters.NumberFilter(field_name='overall_rating', lookup_expr='gte')
    overall_rating_max = django_filters.NumberFilter(field_name='overall_rating', lookup_expr='lte')
    
    # Average rating filter
    average_rating_min = django_filters.NumberFilter(method='filter_by_min_average_rating')
    average_rating_max = django_filters.NumberFilter(method='filter_by_max_average_rating')
    
    # High performers filter
    high_performers = django_filters.BooleanFilter(method='filter_high_performers')

    class Meta:
        model = Performance
        fields = [
            'employee', 'employee_name', 'employee_id', 'department',
            'reviewer', 'reviewer_name', 'review_year', 'review_period_start_from',
            'review_period_start_to', 'review_period_end_from', 'review_period_end_to',
            'review_type', 'overall_rating', 'overall_rating_min', 'overall_rating_max',
            'average_rating_min', 'average_rating_max', 'high_performers'
        ]

    def filter_by_employee_name(self, queryset, name, value):
        """Filter by employee first name or last name"""
        return queryset.filter(
            Q(employee__first_name__icontains=value) | 
            Q(employee__last_name__icontains=value)
        )

    def filter_by_reviewer_name(self, queryset, name, value):
        """Filter by reviewer first name or last name"""
        return queryset.filter(
            Q(reviewer__first_name__icontains=value) | 
            Q(reviewer__last_name__icontains=value)
        )

    def filter_by_min_average_rating(self, queryset, name, value):
        """Filter by minimum average rating"""
        filtered_ids = []
        for performance in queryset:
            if performance.average_rating >= value:
                filtered_ids.append(performance.id)
        return queryset.filter(id__in=filtered_ids)

    def filter_by_max_average_rating(self, queryset, name, value):
        """Filter by maximum average rating"""
        filtered_ids = []
        for performance in queryset:
            if performance.average_rating <= value:
                filtered_ids.append(performance.id)
        return queryset.filter(id__in=filtered_ids)

    def filter_high_performers(self, queryset, name, value):
        """Filter high performers (average rating >= 4.0)"""
        if value:
            filtered_ids = []
            for performance in queryset:
                if performance.average_rating >= 4.0:
                    filtered_ids.append(performance.id)
            return queryset.filter(id__in=filtered_ids)
        else:
            filtered_ids = []
            for performance in queryset:
                if performance.average_rating < 4.0:
                    filtered_ids.append(performance.id)
            return queryset.filter(id__in=filtered_ids)
