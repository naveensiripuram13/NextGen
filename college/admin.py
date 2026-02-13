from django.contrib import admin

from .models import Student, Subject, Exam, Mark, FeeStructure


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ("course", "year", "hostel_status", "total_fee")
    list_filter = ("course", "year", "hostel_status")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "roll_number",
        "admin_number",
        "course",
        "year",
        "hostel_status",
        "fee_total",
        "fee_paid",
    )
    search_fields = ("full_name", "roll_number", "admin_number", "mobile_number")
    list_filter = ("course", "year", "hostel_status")


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "course", "year")
    list_filter = ("course", "year")


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("name", "year")
    list_filter = ("year",)


@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ("student", "subject", "exam", "marks_obtained", "max_marks")
    list_filter = ("subject__course", "exam__year")

from django.contrib import admin

# Register your models here.
