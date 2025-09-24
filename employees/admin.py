"""
Django Admin configuration for Employee Management System
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Department, Employee, Salary, Attendance, Performance


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'manager', 'employee_count', 'budget', 'location', 'is_active', 'established_date']
    list_filter = ['is_active', 'established_date', 'location']
    search_fields = ['name', 'description', 'location']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at', 'employee_count']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'manager')
        }),
        ('Financial & Location', {
            'fields': ('budget', 'location', 'established_date')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Metadata', {
            'fields': ('employee_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def employee_count(self, obj):
        return obj.employee_count
    employee_count.short_description = 'Active Employees'


class SalaryInline(admin.TabularInline):
    model = Salary
    extra = 0
    readonly_fields = ['created_at']
    fields = ['amount', 'currency', 'salary_type', 'effective_date', 'end_date', 'bonus_eligible', 'overtime_eligible']


class AttendanceInline(admin.TabularInline):
    model = Attendance
    extra = 0
    readonly_fields = ['created_at', 'updated_at']
    fields = ['date', 'status', 'check_in_time', 'check_out_time', 'hours_worked', 'overtime_hours']
    # Attendance has two FKs to Employee: employee and approved_by
    fk_name = 'employee'


class PerformanceInline(admin.TabularInline):
    model = Performance
    extra = 0
    readonly_fields = ['created_at', 'updated_at', 'average_rating']
    fields = ['review_type', 'review_period_start', 'review_period_end', 'overall_rating', 'reviewer']
    # Performance has two FKs to Employee: employee and reviewer
    fk_name = 'employee'

    def average_rating(self, obj):
        if obj.pk:
            return f"{obj.average_rating:.1f}"
        return "-"
    average_rating.short_description = 'Avg Rating'


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'full_name', 'email', 'department', 'position', 'employment_status', 'is_active', 'hire_date']
    list_filter = ['department', 'employment_status', 'is_active', 'gender', 'hire_date']
    search_fields = ['employee_id', 'first_name', 'last_name', 'email', 'position']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at', 'years_of_service', 'full_name']
    inlines = [SalaryInline, AttendanceInline, PerformanceInline]
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('employee_id', 'first_name', 'last_name', 'full_name', 'email', 'phone_number', 'date_of_birth', 'gender', 'address')
        }),
        ('Employment Details', {
            'fields': ('department', 'position', 'employment_status', 'hire_date', 'termination_date', 'manager', 'is_active')
        }),
        ('Metadata', {
            'fields': ('years_of_service', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Full Name'

    def years_of_service(self, obj):
        return f"{obj.years_of_service} years"
    years_of_service.short_description = 'Years of Service'


@admin.register(Salary)
class SalaryAdmin(admin.ModelAdmin):
    list_display = ['employee', 'amount', 'currency', 'salary_type', 'effective_date', 'end_date', 'bonus_eligible']
    list_filter = ['currency', 'salary_type', 'bonus_eligible', 'overtime_eligible', 'effective_date']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id']
    readonly_fields = ['created_at']
    date_hierarchy = 'effective_date'

    fieldsets = (
        ('Employee & Amount', {
            'fields': ('employee', 'amount', 'currency', 'salary_type')
        }),
        ('Dates', {
            'fields': ('effective_date', 'end_date')
        }),
        ('Benefits', {
            'fields': ('bonus_eligible', 'overtime_eligible')
        }),
        ('Additional Info', {
            'fields': ('notes', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'date', 'status', 'check_in_time', 'check_out_time', 'hours_worked', 'overtime_hours']
    list_filter = ['status', 'date', 'employee__department']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'
    list_editable = ['status', 'hours_worked', 'overtime_hours']

    fieldsets = (
        ('Employee & Date', {
            'fields': ('employee', 'date', 'status')
        }),
        ('Time Tracking', {
            'fields': ('check_in_time', 'check_out_time', 'hours_worked', 'overtime_hours')
        }),
        ('Approval', {
            'fields': ('approved_by', 'notes')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Performance)
class PerformanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'review_type', 'review_period_end', 'overall_rating', 'average_rating_display', 'reviewer']
    list_filter = ['review_type', 'overall_rating', 'review_period_end', 'employee__department']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id', 'reviewer__first_name', 'reviewer__last_name']
    readonly_fields = ['created_at', 'updated_at', 'average_rating_display']
    date_hierarchy = 'review_period_end'

    fieldsets = (
        ('Review Information', {
            'fields': ('employee', 'reviewer', 'review_type', 'review_period_start', 'review_period_end')
        }),
        ('Ratings', {
            'fields': ('overall_rating', 'technical_skills', 'communication_skills', 'teamwork', 'leadership', 'average_rating_display')
        }),
        ('Feedback', {
            'fields': ('goals_achieved', 'areas_for_improvement', 'comments')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def average_rating_display(self, obj):
        if obj.pk:
            avg = obj.average_rating
            color = 'green' if avg >= 4 else 'orange' if avg >= 3 else 'red'
            return format_html(
                '<span style="color: {}; font-weight: bold;">{:.1f}</span>',
                color, avg
            )
        return "-"
    average_rating_display.short_description = 'Average Rating'


# Customize admin site headers
admin.site.site_header = "Employee Management System"
admin.site.site_title = "Employee Admin"
admin.site.index_title = "Welcome to Employee Management System"
