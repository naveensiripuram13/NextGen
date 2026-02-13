from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import models

User = get_user_model()


class FeeStructure(models.Model):
    MPC = "MPC"
    CEC = "CEC"
    BIPC = "BIPC"
    MEC = "MEC"

    COURSE_CHOICES = [
        (MPC, "MPC"),
        (CEC, "CEC"),
        (BIPC, "BiPC"),
        (MEC, "MEC"),
    ]

    FIRST_YEAR = 1
    SECOND_YEAR = 2
    YEAR_CHOICES = [
        (FIRST_YEAR, "First Year"),
        (SECOND_YEAR, "Second Year"),
    ]

    HOSTEL = "HOSTEL"
    DAY_SCHOLAR = "DAY_SCHOLAR"
    HOSTEL_CHOICES = [
        (HOSTEL, "Hostel"),
        (DAY_SCHOLAR, "Day Scholar"),
    ]

    course = models.CharField(max_length=10, choices=COURSE_CHOICES)
    year = models.PositiveSmallIntegerField(choices=YEAR_CHOICES)
    hostel_status = models.CharField(max_length=15, choices=HOSTEL_CHOICES)
    total_fee = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ("course", "year", "hostel_status")

    def __str__(self) -> str:
        return (
            f"{self.course} - {self.get_year_display()} - "
            f"{self.get_hostel_status_display()}: ₹{self.total_fee}"
        )


class Student(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="student_profile"
    )
    full_name = models.CharField(max_length=150)
    admin_number = models.CharField(max_length=50, unique=True)
    roll_number = models.CharField(max_length=50, unique=True)
    date_of_birth = models.DateField()
    mobile_number = models.CharField(max_length=15)
    course = models.CharField(max_length=10, choices=FeeStructure.COURSE_CHOICES)
    year = models.PositiveSmallIntegerField(choices=FeeStructure.YEAR_CHOICES)
    hostel_status = models.CharField(
        max_length=15, choices=FeeStructure.HOSTEL_CHOICES, default=FeeStructure.DAY_SCHOLAR
    )

    fee_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fee_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self) -> str:
        return f"{self.full_name} ({self.roll_number})"

    def save(self, *args, **kwargs):
        """
        Automatically keep fee_total in sync with the fee structure
        whenever course/year/hostel_status change.
        """
        try:
            fs = FeeStructure.objects.get(
                course=self.course,
                year=self.year,
                hostel_status=self.hostel_status,
            )
            self.fee_total = fs.total_fee
        except FeeStructure.DoesNotExist:
            # If no structure exists, keep whatever fee_total is already set.
            pass

        super().save(*args, **kwargs)

    @property
    def fee_remaining(self):
        return self.fee_total - self.fee_paid


class Subject(models.Model):
    name = models.CharField(max_length=100)
    course = models.CharField(max_length=10, choices=FeeStructure.COURSE_CHOICES)
    year = models.PositiveSmallIntegerField(choices=FeeStructure.YEAR_CHOICES)

    def __str__(self) -> str:
        return f"{self.name} ({self.course} - {self.get_year_display()})"


class Exam(models.Model):
    name = models.CharField(max_length=100)
    year = models.PositiveSmallIntegerField(choices=FeeStructure.YEAR_CHOICES)

    def __str__(self) -> str:
        return f"{self.name} ({self.get_year_display()})"


class Mark(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="marks")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    max_marks = models.DecimalField(max_digits=5, decimal_places=2, default=100)

    class Meta:
        unique_together = ("student", "subject", "exam")

    def __str__(self) -> str:
        return f"{self.student.roll_number} - {self.subject.name} - {self.exam.name}"

    def clean(self):
        """
        Ensure subject belongs to the same course and year as the student.
        This guarantees MPC students get MPC subjects, MEC students get MEC subjects, etc.
        """
        super().clean()
        if self.student_id and self.subject_id:
            if (
                self.subject.course != self.student.course
                or self.subject.year != self.student.year
            ):
                raise ValidationError(
                    "Selected subject does not match the student's course/year."
                )

