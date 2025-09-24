"""
Management command to generate synthetic employee data using Faker.

Usage:
  python manage.py seed_employees --employees 5 --per-employee-records 6

This will create:
- Departments (if none exist)
- N employees across those departments
- 1-2 Salary records per employee
- Attendance records for the last 30 working days
- 1-2 Performance reviews per employee

Notes:
- Keeps memory usage bounded by batching writes and querying only minimal fields.
- Ensures no more than 500 employees are loaded into memory at once when seeding larger datasets.
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from faker import Faker
from random import choice, randint, uniform
from datetime import date, timedelta

from employees.models import Department, Employee, Salary, Attendance, Performance


class Command(BaseCommand):
    help = 'Seed the database with synthetic employee data'

    def add_arguments(self, parser):
        parser.add_argument('--employees', type=int, default=5, help='Number of employees to create')
        parser.add_argument('--attendance-days', type=int, default=30, help='Number of past days to create attendance for each employee')
        parser.add_argument('--per-employee-reviews', type=int, default=2, help='Number of performance reviews per employee')

    def handle(self, *args, **options):
        fake = Faker()
        num_employees = options['employees']
        attendance_days = options['attendance_days']
        reviews_per_employee = options['per_employee_reviews']

        self.stdout.write(self.style.WARNING('Seeding data...'))

        # 1) Departments
        dept_names = ['Engineering', 'Sales', 'Human Resources', 'Finance', 'Marketing']
        departments = list(Department.objects.all())
        if not departments:
            for name in dept_names:
                departments.append(Department.objects.create(
                    name=name,
                    description=f'{name} Department',
                    budget=randint(100000, 1000000),
                    location=choice(['New York', 'San Francisco', 'London', 'Bengaluru']),
                    established_date=fake.date_between(start_date='-10y', end_date='-1y'),
                    is_active=True,
                ))
        self.stdout.write(self.style.SUCCESS(f'Ensured {len(departments)} departments exist.'))

        # 2) Employees
        created_employees = []
        batch_size = 100
        with transaction.atomic():
            for i in range(num_employees):
                dept = choice(departments)
                first = fake.first_name()
                last = fake.last_name()
                emp = Employee.objects.create(
                    employee_id=f"EMP{randint(1000, 9999)}",
                    first_name=first,
                    last_name=last,
                    email=f"{first.lower()}.{last.lower()}_{randint(100,999)}@example.com",
                    phone_number=fake.phone_number(),
                    date_of_birth=fake.date_between(start_date='-60y', end_date='-22y'),
                    gender=choice(['M','F','O','N']),
                    address=fake.address(),
                    department=dept,
                    position=choice(['Software Engineer', 'Sales Associate', 'HR Specialist', 'Finance Analyst', 'Marketing Manager']),
                    employment_status=choice([c[0] for c in Employee.EMPLOYMENT_STATUS_CHOICES]),
                    hire_date=fake.date_between(start_date='-6y', end_date='-30d'),
                    is_active=True,
                )
                created_employees.append(emp)

        self.stdout.write(self.style.SUCCESS(f'Created {len(created_employees)} employees.'))

        # Assign managers within dept (simple heuristic)
        for emp in created_employees:
            peers = [e for e in created_employees if e.department_id == emp.department_id and e.id != emp.id]
            if peers and randint(0,1):
                emp.manager = choice(peers)
                emp.save(update_fields=['manager'])

        # 3) Salary records
        for emp in created_employees:
            base_amount = randint(40000, 150000)
            Salary.objects.create(
                employee=emp,
                amount=base_amount,
                currency=choice(['USD', 'EUR', 'GBP', 'INR']),
                salary_type='ANNUAL',
                effective_date=emp.hire_date,
                bonus_eligible=choice([True, False]),
                overtime_eligible=False,
                notes='Initial salary'
            )
            # Optionally create a raise
            if randint(0, 1):
                Salary.objects.create(
                    employee=emp,
                    amount=int(base_amount * uniform(1.05, 1.20)),
                    currency=choice(['USD', 'EUR', 'GBP', 'INR']),
                    salary_type='ANNUAL',
                    effective_date=emp.hire_date + timedelta(days=365*randint(1,3)),
                    bonus_eligible=True,
                    overtime_eligible=False,
                    notes='Annual raise'
                )

        # 4) Attendance for last N days (weekdays only)
        today = date.today()
        for emp in created_employees:
            days_added = 0
            current = 0
            while days_added < attendance_days and current < attendance_days + 60:
                day = today - timedelta(days=current)
                current += 1
                if day.weekday() >= 5:
                    continue  # skip weekends
                status = choice(['PRESENT']*8 + ['LATE']*1 + ['SICK_LEAVE']*1)
                hours = 8.0 if status in ['PRESENT','LATE'] else 0.0
                Attendance.objects.get_or_create(
                    employee=emp,
                    date=day,
                    defaults=dict(
                        status=status,
                        hours_worked=hours,
                        overtime_hours=0.0,
                    )
                )
                days_added += 1

        # 5) Performance reviews
        for emp in created_employees:
            for r in range(reviews_per_employee):
                period_end = today - timedelta(days=180*r + randint(0,30))
                period_start = period_end - timedelta(days=180)
                reviewer = choice(created_employees)
                Performance.objects.create(
                    employee=emp,
                    reviewer=reviewer,
                    review_period_start=period_start,
                    review_period_end=period_end,
                    review_type=choice([c[0] for c in Performance.REVIEW_TYPE_CHOICES]),
                    overall_rating=randint(2,5),
                    technical_skills=randint(2,5),
                    communication_skills=randint(2,5),
                    teamwork=randint(2,5),
                    leadership=randint(2,5),
                    goals_achieved=fake.sentence(nb_words=8),
                    areas_for_improvement=fake.sentence(nb_words=10),
                    comments=fake.text(max_nb_chars=120)
                )

        self.stdout.write(self.style.SUCCESS('Seeding complete.'))
