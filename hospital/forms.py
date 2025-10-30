from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm,PasswordChangeForm
from django.contrib.auth.hashers import make_password
from .models import (
    User, Doctor, Patient, Staff,
    Appointment, Prescription, Feedback,
    Department, HospitalImage
)

# =========================================================
# USER FORMS
# =========================================================
class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match")
        return cleaned_data


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'address', 'role', 'password1', 'password2']


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'address', 'role', 'status']


class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )


# =========================================================
# DOCTOR FORMS
# =========================================================
class DoctorForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=False)
    confirm_password = forms.CharField(widget=forms.PasswordInput, required=False)

    class Meta:
        model = Doctor
        fields = [
            "username", "email", "password", "confirm_password",
            "department", "qualification", "experience",
            "photo", "bio", "availability"
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-fill username/email from linked user
        if self.instance and self.instance.user:
            self.fields['username'].initial = self.instance.user.username
            self.fields['email'].initial = self.instance.user.email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password or confirm_password:
            if password != confirm_password:
                raise forms.ValidationError("Passwords do not match")
        return cleaned_data

    def save(self, commit=True):
        doctor = super().save(commit=False)
        user = doctor.user

        # Update username/email
        user.username = self.cleaned_data['username']
        user.email = self.cleaned_data['email']

        # Update password only if provided
        password = self.cleaned_data.get("password")
        if password:
            user.password = make_password(password)

        if commit:
            user.save()
            doctor.user = user
            doctor.save()

        return doctor

# =========================================================
# PATIENT FORMS
# =========================================================
class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['user', 'age', 'gender', 'blood_group']


# =========================================================
# STAFF FORMS
# =========================================================
class StaffForm(forms.ModelForm):
    staff_type = forms.CharField(   # 👈 extra input field
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Nurse, Receptionist'})
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False,
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'role', 'password']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = "staff"  # force role to staff

        staff_type = self.cleaned_data.get('staff_type')
        if staff_type:
            user.first_name = f"{user.first_name} ({staff_type})"  # append in name

        if commit:
            user.save()
        return user

# =========================================================
# DEPARTMENT FORMS
# =========================================================
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description']


# =========================================================
# APPOINTMENT FORMS
# =========================================================
# forms.py

class AppointmentForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=True)
    confirm_password = forms.CharField(widget=forms.PasswordInput, required=True)

    class Meta:
        model = Appointment
        fields = [
            'first_name', 'middle_name', 'last_name',
            'dob', 'gender', 'blood_group',
            'contact', 'email', 'address',
            'department', 'symptoms',
            'appointment_date', 'appointment_time'
        ]
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
            'appointment_date': forms.DateInput(attrs={'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'type': 'time'}),
            'symptoms': forms.Textarea(attrs={'rows': 4}),
        }

    def clean(self):
        cleaned_data = super().clean()
        pw = cleaned_data.get('password')
        pwc = cleaned_data.get('confirm_password')
        if pw != pwc:
            raise forms.ValidationError("Passwords do not match!")
        return cleaned_data

    def save(self, commit=True):
        # Check if user already exists
        email = self.cleaned_data['email']
        if not User.objects.filter(username=email).exists():
            user = User.objects.create(
                username=email,
                email=email,
                password=make_password(self.cleaned_data['password']),
                role='patient',
                first_name=self.cleaned_data['first_name'],
                last_name=self.cleaned_data['last_name']
            )
            # Create patient profile
            patient = Patient.objects.create(
                user=user,
                age=2025 - self.cleaned_data['dob'].year,  # simple age calculation
                gender=self.cleaned_data['gender'],
                blood_group=self.cleaned_data['blood_group']
            )
        else:
            user = User.objects.get(username=email)
            patient = user.patient_profile

        # Create appointment
        appointment = super().save(commit=False)
        appointment.patient = patient
        if commit:
            appointment.save()
        return appointment

# =========================================================
# PRESCRIPTION FORMS
# =========================================================
class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['appointment', 'doctor', 'patient', 'diagnosis', 'medicines', 'instructions']


# =========================================================
# FEEDBACK FORMS
# =========================================================
class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['patient', 'message', 'rating']


# =========================================================
# HOSPITAL IMAGE FORMS
# =========================================================
class HospitalImageForm(forms.ModelForm):
    class Meta:
        model = HospitalImage
        fields = ['title', 'image_path']
