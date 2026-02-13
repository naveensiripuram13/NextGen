from django import forms
from django.contrib.auth import get_user_model

from .models import Student, FeeStructure


User = get_user_model()


class StudentRegistrationForm(forms.ModelForm):
    """
    Registration form for students.

    Username will be the roll number.
    Initial password will be the Date of Birth in DDMMYYYY format.
    """

    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}), label="Date of Birth"
    )

    class Meta:
        model = Student
        fields = [
            "full_name",
            "admin_number",
            "roll_number",
            "date_of_birth",
            "mobile_number",
            "course",
            "year",
            "hostel_status",
        ]

    def clean_roll_number(self):
        roll = self.cleaned_data["roll_number"]
        if User.objects.filter(username=roll).exists():
            raise forms.ValidationError("A user with this roll number already exists.")
        return roll

    def save(self, commit=True):
        student = super().save(commit=False)
        roll = self.cleaned_data["roll_number"]
        dob = self.cleaned_data["date_of_birth"]
        password_raw = dob.strftime("%d%m%Y")

        user = User.objects.create_user(
            username=roll,
            password=password_raw,
        )
        student.user = user

        # Try to auto-fill fee_total from FeeStructure
        try:
            fs = FeeStructure.objects.get(
                course=student.course,
                year=student.year,
                hostel_status=student.hostel_status,
            )
            student.fee_total = fs.total_fee
        except FeeStructure.DoesNotExist:
            # Leave default fee_total if structure is not defined
            pass

        if commit:
            student.save()

        return student


class StudentPasswordResetForm(forms.Form):
    roll_number = forms.CharField(label="Roll Number", max_length=50)
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}), label="Date of Birth"
    )
    new_password = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput,
        min_length=6,
    )
    confirm_password = forms.CharField(
        label="Confirm New Password",
        widget=forms.PasswordInput,
        min_length=6,
    )

    def clean(self):
        cleaned_data = super().clean()
        pwd1 = cleaned_data.get("new_password")
        pwd2 = cleaned_data.get("confirm_password")
        if pwd1 and pwd2 and pwd1 != pwd2:
            raise forms.ValidationError("New password and confirm password must match.")
        return cleaned_data

