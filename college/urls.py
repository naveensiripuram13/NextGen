from django.urls import path
from django.contrib.auth.views import LogoutView

from . import views

urlpatterns = [
    path("", views.landing_page, name="landing"),
    # Student-facing
    path("student/register/", views.student_register, name="student_register"),
    path("student/login/", views.StudentLoginView.as_view(), name="student_login"),
    path(
        "student/password-reset/",
        views.student_password_reset,
        name="student_password_reset",
    ),
    path(
        "student/logout/",
        LogoutView.as_view(next_page="landing"),
        name="student_logout",
    ),
    path("student/dashboard/", views.student_dashboard, name="student_dashboard"),
    # College management-facing dashboards
    path("management/", views.management_dashboard, name="management_dashboard"),
    path(
        "management/students/",
        views.management_student_list,
        name="management_student_list",
    ),
    path(
        "management/students/<int:pk>/",
        views.management_student_detail,
        name="management_student_detail",
    ),
]

