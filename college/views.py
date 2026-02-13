from collections import defaultdict

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404

from .forms import StudentRegistrationForm, StudentPasswordResetForm
from .models import Student


def landing_page(request):
    """
    Landing page with scrolling college name and navigation to
    college management (admin) and student login/registration.
    """
    return render(request, "landing.html")


class StudentLoginView(LoginView):
    template_name = "student/login.html"

    def get_success_url(self):
        return self.get_redirect_url() or "/student/dashboard/"


def student_register(request):
    """
    Allow students to register themselves.
    Username = roll number, password = DOB (DDMMYYYY).
    """
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(
                request,
                f"Registration successful! Your login ID is {student.roll_number} and "
                f"your password is your Date of Birth in DDMMYYYY format.",
            )
            return redirect("student_login")
    else:
        form = StudentRegistrationForm()

    return render(request, "student/register.html", {"form": form})


def student_password_reset(request):
    """
    Simple password reset for students:
    - Input: Roll Number + Date of Birth + New Password
    - If roll + DOB match a student, update the user's password.
    """
    if request.method == "POST":
        form = StudentPasswordResetForm(request.POST)
        if form.is_valid():
            roll = form.cleaned_data["roll_number"]
            dob = form.cleaned_data["date_of_birth"]
            new_password = form.cleaned_data["new_password"]

            try:
                student = Student.objects.get(roll_number=roll, date_of_birth=dob)
            except Student.DoesNotExist:
                messages.error(
                    request,
                    "No student found with this roll number and date of birth.",
                )
            else:
                user = student.user
                user.set_password(new_password)
                user.save()
                messages.success(
                    request,
                    "Password updated successfully. Please login with your new password.",
                )
                return redirect("student_login")
    else:
        form = StudentPasswordResetForm()

    return render(request, "student/password_reset.html", {"form": form})


@login_required
def student_dashboard(request):
    """
    Student dashboard: show personal details, fee summary, and marks.
    Student can only view, not edit.
    """
    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, "No student profile linked with this account.")
        return redirect("student_login")

    marks = student.marks.select_related("subject", "exam").order_by(
        "exam__year", "exam__name", "subject__name"
    )

    # Build year-wise summary for results (1st year vs 2nd year)
    year_summary = defaultdict(
        lambda: {"total_obtained": 0, "total_max": 0, "has_fail": False}
    )
    PASS_PERCENT_PER_SUBJECT = 35

    for mark in marks:
        summary = year_summary[mark.exam.year]
        summary["total_obtained"] += float(mark.marks_obtained)
        summary["total_max"] += float(mark.max_marks)
        if mark.max_marks > 0:
            subject_percent = (float(mark.marks_obtained) / float(mark.max_marks)) * 100
            if subject_percent < PASS_PERCENT_PER_SUBJECT:
                summary["has_fail"] = True

    # Convert to a list with computed percentage and grade
    year_summaries = []
    for year, data in sorted(year_summary.items()):
        if data["total_max"] <= 0:
            continue
        percent = (data["total_obtained"] / data["total_max"]) * 100
        if percent >= 75:
            grade = "A"
        elif percent >= 60:
            grade = "B"
        elif percent >= 50:
            grade = "C"
        elif percent >= 35:
            grade = "D"
        else:
            grade = "F"

        result = "Pass" if not data["has_fail"] and percent >= 35 else "Fail"
        year_label = "First Year" if year == 1 else "Second Year"

        year_summaries.append(
            {
                "year": year,
                "year_label": year_label,
                "total_obtained": round(data["total_obtained"], 2),
                "total_max": round(data["total_max"], 2),
                "percent": round(percent, 2),
                "grade": grade,
                "result": result,
            }
        )

    context = {
        "student": student,
        "marks": marks,
        "year_summaries": year_summaries,
    }
    return render(request, "student/dashboard.html", context)


def _staff_check(user):
    return user.is_staff


staff_required = user_passes_test(_staff_check, login_url="/admin/login/")


@staff_required
def management_dashboard(request):
    """
    Simple dashboard for college management with key stats.
    """
    total_students = Student.objects.count()
    first_year = Student.objects.filter(year=1).count()
    second_year = Student.objects.filter(year=2).count()
    hostel = Student.objects.filter(hostel_status="HOSTEL").count()
    day_scholar = Student.objects.filter(hostel_status="DAY_SCHOLAR").count()

    fee_totals = Student.objects.aggregate(
        total_fee=Sum("fee_total"),
        total_paid=Sum("fee_paid"),
    )
    total_fee = fee_totals["total_fee"] or 0
    total_paid = fee_totals["total_paid"] or 0
    total_remaining = total_fee - total_paid

    context = {
        "total_students": total_students,
        "first_year": first_year,
        "second_year": second_year,
        "hostel": hostel,
        "day_scholar": day_scholar,
        "total_fee": total_fee,
        "total_paid": total_paid,
        "total_remaining": total_remaining,
    }
    return render(request, "management/dashboard.html", context)


@staff_required
def management_student_list(request):
    """
    View all students with basic filters for management.
    """
    students = Student.objects.all().order_by("course", "year", "roll_number")

    course = request.GET.get("course")
    year = request.GET.get("year")
    hostel_status = request.GET.get("hostel_status")
    search = request.GET.get("search")

    if course:
        students = students.filter(course=course)
    if year:
        students = students.filter(year=year)
    if hostel_status:
        students = students.filter(hostel_status=hostel_status)
    if search:
        students = students.filter(
            full_name__icontains=search
        ) | students.filter(roll_number__icontains=search)

    context = {
        "students": students,
        "selected_course": course or "",
        "selected_year": year or "",
        "selected_hostel_status": hostel_status or "",
        "search": search or "",
    }
    return render(request, "management/student_list.html", context)


@staff_required
def management_student_detail(request, pk):
    """
    Detailed view of a single student for management.
    """
    student = get_object_or_404(Student, pk=pk)
    marks = student.marks.select_related("subject", "exam").order_by(
        "exam__year", "exam__name", "subject__name"
    )

    return render(
        request,
        "management/student_detail.html",
        {
            "student": student,
            "marks": marks,
        },
    )
