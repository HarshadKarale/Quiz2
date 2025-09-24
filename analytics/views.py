"""
Analytics endpoints and simple Plotly visualization page.
"""
from django.shortcuts import render
from django.db.models import Count, Avg, Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from employees.models import Employee, Department, Attendance, Performance, Salary
import plotly.graph_objs as go
import plotly.offline as opy


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_summary(request):
    """Return key metrics for dashboards"""
    total_employees = Employee.objects.count()
    active_employees = Employee.objects.filter(is_active=True).count()

    by_department = list(
        Department.objects.filter(is_active=True)
        .annotate(count=Count('employees', filter=Q(employees__is_active=True)))
        .values('name', 'count')
        .order_by('-count')
    )

    status_breakdown = {}
    for code, _ in Employee.EMPLOYMENT_STATUS_CHOICES:
        status_breakdown[code] = Employee.objects.filter(employment_status=code, is_active=True).count()

    avg_rating = Performance.objects.aggregate(avg=Avg('overall_rating'))['avg'] or 0

    payload = {
        'total_employees': total_employees,
        'active_employees': active_employees,
        'by_department': by_department,
        'employment_status_breakdown': status_breakdown,
        'average_overall_rating': round(avg_rating, 2),
    }
    return Response(payload, status=status.HTTP_200_OK)


def analytics_charts(request):
    """Simple HTML page rendering Plotly charts using server-side data"""
    depts = Department.objects.filter(is_active=True).annotate(count=Count('employees', filter=Q(employees__is_active=True))).values_list('name', 'count')
    labels = [d[0] for d in depts]
    values = [d[1] for d in depts]

    bar = go.Bar(x=labels, y=values, marker=dict(color="#4e79a7"))
    layout = go.Layout(title="Active Employees by Department", xaxis=dict(title="Department"), yaxis=dict(title="Employees"))
    fig = go.Figure(data=[bar], layout=layout)
    div = opy.plot(fig, auto_open=False, output_type='div', include_plotlyjs=True)

    return render(request, 'analytics/charts.html', { 'plot_div': div })
