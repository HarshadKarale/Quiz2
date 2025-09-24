from django.urls import path
from . import views

urlpatterns = [
    # Departments
    path('departments/', views.DepartmentListCreateView.as_view(), name='department-list-create'),
    path('departments/<int:pk>/', views.DepartmentDetailView.as_view(), name='department-detail'),

    # Employees
    path('', views.EmployeeListCreateView.as_view(), name='employee-list-create'),
    path('<int:pk>/', views.EmployeeDetailView.as_view(), name='employee-detail'),

    # Salary
    path('salaries/', views.SalaryListCreateView.as_view(), name='salary-list-create'),

    # Attendance
    path('attendance/', views.AttendanceListCreateView.as_view(), name='attendance-list-create'),

    # Performance
    path('performance/', views.PerformanceListCreateView.as_view(), name='performance-list-create'),

    # Utilities
    path('export/csv/', views.export_employees_csv, name='export-employees-csv'),
    path('statistics/', views.employee_statistics, name='employee-statistics'),
]
