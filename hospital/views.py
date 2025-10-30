from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db.models import Count
from django.core.mail import send_mail, EmailMessage
from django.conf import settings
from django.utils import timezone
from .models import *
from .forms import *
from datetime import datetime
from django.db.models import Q
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
import random
# ======================================================
# Utility Functions
# ======================================================
def is_admin(user):
    return user.role == 'admin'

def is_doctor(user):
    return user.role == 'doctor'

def is_staff(user):
    return user.role == 'staff'

def is_patient(user):
    return user.role == 'patient'
# ======================================================
# Authentication Views
# ======================================================
def user_login(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username").strip()
        password = request.POST.get("password").strip()

        #  Try email login first, else fallback to username
        try:
            user_obj = User.objects.get(email=username_or_email)
            username = user_obj.username
        except User.DoesNotExist:
            username = username_or_email  

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if not user.role:  # 🚨 Catch missing role
                messages.error(request, "Role not assigned. Contact admin.")
                return redirect("login")

            login(request, user)

            #  Role-based redirect
            if user.role == "admin":
                return redirect("admin_dashboard")
            elif user.role == "doctor":
                return redirect("doctor_dashboard")
            elif user.role == "patient":
                return redirect("patient_dashboard")
            elif user.role == "staff":
                return redirect("staff_dashboard")
            else:
                messages.error(request, "Invalid role. Contact admin.")
                return redirect("login")
        else:
            messages.error(request, "Invalid username/email or password")
            return redirect("login")

    return render(request, "hospital/login.html")


def user_logout(request):
    logout(request)
    return redirect('home')

def about(request):
    return render(request, "hospital/about.html")

def gallery(request):
    return render(request, 'hospital/gallery.html')

def know_more(request):
    return render(request, "hospital/services/know_more.html")

def know_ent(request):
    return render(request, "hospital/services/know_ent.html")

def know_eye(request):
    return render(request, "hospital/services/know_eye.html")

def know_pharmacy(request):
    return render(request, "hospital/services/know_pharmacy.html")

def know_lab(request):
    return render(request, "hospital/services/know_lab.html")

def know_icu(request):
    return render(request, "hospital/services/know_icu.html")

def know_ambulance(request):
    return render(request, "hospital/services/know_ambulance.html")

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password1')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        role = request.POST.get('role')  # admin, doctor, patient, staff
        # Ensure role is valid
        if role not in ['admin', 'doctor', 'patient', 'staff']:
            messages.error(request, "Invalid role selected")
            return redirect('register')
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            address=address,
            role=role if role != 'staff' else 'staff'  # always "staff" for staff users
        )
        # Role-specific profile
        if role == 'patient':
            Patient.objects.create(
                user=user,
                age=request.POST.get('age'),
                gender=request.POST.get('gender'),
                blood_group=request.POST.get('blood_group')
            )
            login(request, user)
            return redirect('patient_dashboard')
        elif role == 'doctor':
            Doctor.objects.create(
                user=user,
                department_id=request.POST.get('department'),
                qualification=request.POST.get('qualification'),
                experience=request.POST.get('experience'),
                availability=request.POST.get('availability'),
                photo=request.FILES.get('photo'),
                bio=request.POST.get('bio')
            )
            login(request, user)
            return redirect('doctor_dashboard')
        elif role == 'staff':
            Staff.objects.create(
                name=f"{first_name} {last_name}",
                email=email,
                role=request.POST.get('staff_role'),  # sub-role like Nurse/Pharmacist
                phone=phone
            )
            login(request, user)
            return redirect('staff_dashboard')
        elif role == 'admin':
            login(request, user)
            return redirect('admin_dashboard')
    return render(request, 'hospital/register.html', {
        'departments': Department.objects.all()
    })
# ======================================================
# Admin Views
# ======================================================
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    stats = {
        'total_patients': Patient.objects.count(),
        'total_doctors': Doctor.objects.count(),
        'total_departments': Department.objects.count(),
        'total_staff': Staff.objects.count(),
        'total_appointments': Appointment.objects.count(),
    }
    recent_appointments = Appointment.objects.select_related('patient', 'doctor').order_by('-created_at')[:5]
    recent_feedbacks = Feedback.objects.select_related('patient').order_by('-created_at')[:5]
    #  Add staff list
    staff_list = Staff.objects.all().order_by('name')
    return render(request, 'hospital/admin/dashboard.html', {
        'stats': stats,
        'recent_appointments': recent_appointments,
        'recent_feedbacks': recent_feedbacks,
        'staff_list': staff_list,
    })

@login_required
@user_passes_test(is_admin)
def manage_departments(request):
    departments = Department.objects.annotate(doctor_count=Count('doctor'))
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get("description")
        if name:
            Department.objects.create(name=name,description=description)
            messages.success(request, 'Department added successfully')
            return redirect('manage_departments')
    return render(request, 'hospital/admin/departments.html', {'departments': departments})

@login_required
@user_passes_test(is_admin)
def edit_department(request, dept_id):
    department = get_object_or_404(Department, id=dept_id)
    if request.method == 'POST':
        department.name = request.POST.get('name')
        department.description = request.POST.get("description")
        department.save()
        messages.success(request, 'Department updated successfully')
        return redirect('manage_departments')
    return render(request, 'hospital/admin/edit_department.html', {'department': department})

@login_required
@user_passes_test(is_admin)
def delete_department(request, dept_id):
    department = get_object_or_404(Department, id=dept_id)
    department.delete()
    messages.success(request, 'Department deleted successfully')
    return redirect('manage_departments')

# @login_required
# @user_passes_test(is_admin)
# def add_doctor(request):
#     if request.method == 'POST':
#         username = request.POST.get('username')
#         password = request.POST.get('password')
#         confirm_password = request.POST.get('confirm_password')
#         if password != confirm_password:
#             messages.error(request, "Passwords do not match")
#             return redirect('add_doctor')

#         department_id = request.POST.get('department')
#         department = get_object_or_404(Department, id=department_id)

#         user = User.objects.create_user(username=username, password=password, role='doctor')
#         Doctor.objects.create(
#             user=user,
#             department=department,
#             qualification=request.POST.get('qualification'),
#             experience=request.POST.get('experience'),
#             availability=request.POST.get('availability'),
#             bio=request.POST.get('bio'),
#             photo=request.FILES.get('photo')
#         )
#         messages.success(request, "Doctor added successfully")
#         return redirect('manage_doctors')

#     departments = Department.objects.all()
#     return render(request, 'hospital/admin/add_doctor.html', {'departments': departments})


# # views.py
# @login_required
# @user_passes_test(is_admin)
# def delete_doctor(request, doctor_id):
#     doctor = get_object_or_404(Doctor, id=doctor_id)
#     user = doctor.user
#     if request.method == "POST":
#         doctor.delete()  # deletes doctor first
#         user.delete()    # then deletes user
#         messages.success(request, f"Doctor {user.get_full_name()} deleted successfully.")
#         return redirect('manage_doctors')
#     else:
#         messages.warning(request, "Invalid request method.")
#         return redirect('manage_doctors')

@login_required
@user_passes_test(is_admin)
def manage_patients(request):
    patients = Patient.objects.select_related('user').all()
    return render(request, 'hospital/admin/patients.html', {'patients': patients})

@login_required
@user_passes_test(is_admin)
def edit_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, "Patient updated successfully")
            return redirect('manage_patients')
    else:
        form = PatientForm(instance=patient)
    return render(request, 'hospital/admin/edit_patient.html', {'form': form, 'patient': patient})

@login_required
@user_passes_test(is_admin)
def delete_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    patient.delete()
    messages.success(request, "Patient deleted successfully")
    return redirect('manage_patients')

@login_required
@user_passes_test(is_admin)
def manage_staff(request):
    staff_list = User.objects.filter(role='staff').order_by('first_name')

    return render(request, 'hospital/admin/staff_dashboard.html', {
        'staff_list': staff_list
    })

@login_required
@user_passes_test(is_admin)
def add_staff(request):
    if request.method == 'POST':
        form = StaffForm(request.POST)
        if form.is_valid():
            staff_user = form.save(commit=False)
            staff_user.role = 'staff'
            if form.cleaned_data.get('password'):
                staff_user.set_password(form.cleaned_data['password'])
            else:
                staff_user.set_password('default123')  # optional default password
            staff_user.save()
            messages.success(request, "Staff added successfully")
            return redirect('manage_staff')
    else:
        form = StaffForm()
    return render(request, 'hospital/admin/add_staff.html', {'form': form})
# --------------------------
# Edit Staff
# --------------------------
@login_required
@user_passes_test(is_admin)
def edit_staff(request, user_id):
    staff_user = get_object_or_404(User, id=user_id, role='staff')
    if request.method == 'POST':
        form = StaffForm(request.POST, instance=staff_user)
        if form.is_valid():
            staff_user = form.save(commit=False)
            if form.cleaned_data.get('password'):
                staff_user.set_password(form.cleaned_data['password'])
            staff_user.save()
            messages.success(request, "Staff updated successfully")
            return redirect('manage_staff')
    else:
        form = StaffForm(instance=staff_user)
    return render(request, 'hospital/admin/edit_staff.html', {'form': form})
# --------------------------
# Delete Staff
# --------------------------
@login_required
@user_passes_test(is_admin)
def delete_staff(request, user_id):
    staff_user = get_object_or_404(User, id=user_id, role='staff')
    staff_user.delete()
    messages.success(request, "Staff deleted successfully")
    return redirect('manage_staff')

@login_required
def staff_profile(request):
    # Fetch the Staff object for the logged-in user
    staff = get_object_or_404(Staff, email=request.user.email)

    if request.method == "POST":
        if 'update_profile' in request.POST:
            form = StaffForm(request.POST, instance=staff)
            if form.is_valid():
                staff = form.save(commit=False)
                # Update user's email if changed
                request.user.email = form.cleaned_data.get('email')
                request.user.save()
                staff.save()
                messages.success(request, "Profile updated successfully!")
                return redirect('staff_dashboard')
            else:
                messages.error(request, "Please correct the errors below.")
                password_form = PasswordChangeForm(user=request.user)

        elif 'change_password' in request.POST:
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            form = StaffForm(instance=staff)
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, password_form.user)
                messages.success(request, "Password changed successfully!")
                return redirect('staff_dashboard')
            else:
                messages.error(request, "Please correct the errors below.")
    else:
        form = StaffForm(instance=staff)
        password_form = PasswordChangeForm(user=request.user)

    return render(request, 'hospital/staff/staff_profile.html', {
        'form': form,
        'password_form': password_form
    })

@login_required
@user_passes_test(is_admin)
def manage_appointments(request):
    appointments = Appointment.objects.select_related('patient', 'doctor', 'department').all()
    return render(request, 'hospital/admin/appointments.html', {'appointments': appointments})

# Admin – Assign Appointments (with date & time)
@login_required
@user_passes_test(is_admin)
def assign_appointments(request):
    pending_appointments = Appointment.objects.filter(status="pending")
    denied_appointments = Appointment.objects.filter(status="denied")

    if request.method == "POST":
        appointment_id = request.POST.get("appointment_id")
        doctor_id = request.POST.get("doctor")

        if not appointment_id or not doctor_id:
            messages.error(request, "Please select both patient and doctor")
            return redirect("assign_appointments")

        appointment = get_object_or_404(Appointment, id=appointment_id)
        doctor = get_object_or_404(Doctor, id=doctor_id)

        appointment.doctor = doctor
        appointment.status = "approved"
        appointment.save()
        messages.success(request, f"Doctor {doctor.user.get_full_name()} assigned to {appointment.first_name} {appointment.last_name} successfully")
        return redirect("assign_appointments")
    doctors = Doctor.objects.all()
    return render(request, "hospital/admin/assign_appointments.html", {
        "appointments": pending_appointments,
        "denied_appointments": denied_appointments,
        "doctors": doctors,
    })
    
@login_required
@user_passes_test(is_admin)
def view_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    return render(request, 'hospital/admin/view_patient.html', {'patient': patient})

@login_required
@user_passes_test(is_admin)
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "User details updated successfully.")
            return redirect("admin_dashboard")
    else:
        form = UserForm(instance=user)
    return render(request, "hospital/admin/edit_user.html", {"form": form, "user": user})

@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        user.delete()
        messages.success(request, "User deleted successfully.")
        return redirect("admin_dashboard")
    return render(request, "hospital/admin/confirm_delete_user.html", {"user": user})

@login_required
@user_passes_test(is_admin)
def terminate_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        user.status = "terminated"
        user.save()
        messages.success(request, f"User {user.username} has been terminated.")
        return redirect("admin_dashboard")
    return render(request, "hospital/admin/confirm_terminate_user.html", {"user": user})

@login_required
@user_passes_test(is_admin)
def update_appointment_status(request, appointment_id, status):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if status not in ['pending', 'approved', 'rejected', 'completed']:
        messages.error(request, "Invalid status")
        return redirect('manage_appointments')
    appointment.status = status
    appointment.save()
    messages.success(request, f"Appointment {appointment_id} status updated to {status}.")
    return redirect('manage_appointments')

@login_required
@user_passes_test(is_admin)
def view_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    return render(request, 'hospital/admin/view_appointment.html', {'appointment': appointment})
# ======================================================
# Doctor Views
# ======================================================
# def is_doctor(user):
#     return user.is_authenticated and user.role == "doctor"

# @login_required
# @user_passes_test(is_doctor)
# def doctor_dashboard(request):
#     doctor = request.user.doctor_profile
#     today = timezone.now().date()

#     #  Today’s appointments
#     today_appointments = Appointment.objects.filter(
#         doctor=doctor,
#         appointment_date=today
#     ).exclude(status__in=["cancelled", "completed"]).order_by("appointment_time")

#     #  Upcoming appointments
#     upcoming_appointments = Appointment.objects.filter(
#         doctor=doctor,
#         appointment_date__gt=today
#     ).exclude(status__in=["cancelled", "completed"]).order_by("appointment_date", "appointment_time")

#     # Recent patients (linked to doctor)
#     recent_patients = Patient.objects.filter(
#         appointment__doctor=doctor
#     ).distinct().order_by("-appointment__created_at")[:5]

#     return render(request, "hospital/doctor/dashboard.html", {
#         "today_appointments": today_appointments,
#         "upcoming_appointments": upcoming_appointments,
#         "recent_patients": recent_patients,

def doctor_add_prescription(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if request.method == 'POST':
        diagnosis = request.POST.get('diagnosis')
        medicines = request.POST.get('medicines')
        instructions = request.POST.get('instructions')

        if diagnosis and medicines and instructions:
            Prescription.objects.create(
                appointment=appointment,
                doctor=appointment.doctor,
                patient=appointment.patient,
                diagnosis=diagnosis,
                medicines=medicines,
                instructions=instructions
            )
            appointment.status = 'completed'
            appointment.save()
            messages.success(request, "Appointment marked as completed and prescription saved.")
        return redirect('doctor_dashboard')

#     })
@login_required
@user_passes_test(is_doctor)
def doctor_appointments(request):
    doctor = request.user.doctor_profile
    appointments = Appointment.objects.filter(doctor=doctor).order_by('-appointment_date', '-appointment_time')
    return render(request, 'hospital/doctor/appointments.html', {'appointments': appointments})

@login_required
@user_passes_test(is_doctor)
def create_prescription(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.appointment = appointment
            prescription.doctor = request.user.doctor_profile
            prescription.patient = appointment.patient
            prescription.save()
            appointment.status = 'completed'
            appointment.save()
            messages.success(request, "Prescription created successfully")
            return redirect('doctor_appointments')
    else:
        form = PrescriptionForm()
    return render(request, 'hospital/doctor/prescriptions.html', {'form': form, 'appointment': appointment})
# ======================================================
# Staff Views
# ======================================================
@login_required
def staff_dashboard(request):
    user = request.user

    # Get staff object
    try:
        staff = Staff.objects.get(email=user.email)
    except Staff.DoesNotExist:
        staff = None

    today = timezone.now().date()

    # Today's appointments (pending + approved)
    today_appointments = Appointment.objects.filter(
        appointment_date=today,
        status__in=['pending', 'approved']
    ).count()

    # New patients today
    new_patients = Patient.objects.filter(
        user__date_joined__date=today
    ).count()

    # Pending appointments: approved but not completed
    pending_appointments = Appointment.objects.filter(
        status='approved'
    ).count()

    # Recent appointments (last 5)
    recent_appointments = Appointment.objects.order_by('-appointment_date', '-appointment_time')[:5]

    # Recent patients (last 5)
    recent_patients = Patient.objects.order_by('-user__date_joined')[:5]

    context = {
        'staff': staff,
        'today_appointments': today_appointments,
        'new_patients': new_patients,
        'pending_appointments': pending_appointments,
        'recent_appointments': recent_appointments,
        'recent_patients': recent_patients,
    }
    return render(request, 'hospital/staff/dashboard.html', context)

@login_required
@user_passes_test(is_staff)
def staff_appointments(request):
    appointments = Appointment.objects.select_related('patient', 'doctor', 'department').all()
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.status = 'approved'
            appointment.save()
            messages.success(request, "Appointment approved successfully")
            return redirect('staff_appointments')
    else:
        form = AppointmentForm()
    return render(request, 'hospital/staff/appointments.html', {'appointments': appointments, 'form': form})
# ======================================================
# Patient Views
# ======================================================
# Random data for prescriptions
MEDICINES = [
    "Paracetamol 500mg",
    "Ibuprofen 400mg",
    "Amoxicillin 250mg",
    "Cetirizine 10mg",
    "Azithromycin 500mg",
    "Metformin 500mg",
]
INSTRUCTIONS = [
    "Take after meals",
    "Take before meals",
    "Twice a day",
    "Once a day",
    "At night",
]
DIAGNOSIS = [
    "General Checkup",
    "Flu Symptoms",
    "Minor Infection",
    "Allergy Reaction",
    "Vitamin Deficiency"
]

@login_required
def patient_dashboard(request):
    patient = request.user.patient_profile
    today = timezone.now().date()

    # ----------------------
    # Handle Feedback Form Submission
    # ----------------------
    if request.method == "POST":
        message = request.POST.get("message")
        rating = request.POST.get("rating")
        if message and rating:
            Feedback.objects.create(
                patient=patient,
                message=message,
                rating=int(rating)
            )
        return redirect('patient_dashboard')

    # ----------------------
    # Pending & Confirmed Appointments
    # ----------------------
    pending_appointments = Appointment.objects.filter(
        patient=patient,
        status='pending'
    ).exclude(status='cancelled').order_by('-created_at')

    confirmed_appointments = Appointment.objects.filter(
        patient=patient,
        status='approved',
        appointment_date__gte=today
    ).exclude(status='cancelled').order_by('appointment_date', 'appointment_time')

    # ----------------------
    # Completed Appointments & Prescriptions
    # ----------------------
    completed_appointments = Appointment.objects.filter(
        patient=patient,
        status='completed'
    ).select_related('doctor').order_by('-appointment_date', '-appointment_time')

    # Get all prescriptions for this patient
    prescriptions = Prescription.objects.filter(patient=patient).select_related('doctor', 'appointment').order_by('-created_at')

    # ----------------------
    # Get patient feedbacks
    # ----------------------
    recent_feedbacks = Feedback.objects.filter(patient=patient).order_by('-created_at')[:5]

    return render(request, 'hospital/patient/dashboard.html', {
        'patient': patient,
        'pending_appointments': pending_appointments,
        'confirmed_appointments': confirmed_appointments,
        'completed_appointments': completed_appointments,  # real completed
        'prescriptions': prescriptions,                    # real prescriptions
        'recent_feedbacks': recent_feedbacks
    })

def patient_prescriptions(request):
    # Get patient object linked to the logged-in user
    patient = request.user.patient_profile  # use related_name
    # Get prescriptions for this patient
    recent_prescriptions = Prescription.objects.filter(patient=patient).order_by('-created_at')
    
    return render(request, 'hospital/patient/prescriptions.html', {
        'recent_prescriptions': recent_prescriptions,
        'patient': patient
    })

@login_required
def view_prescription(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk)
    return render(request, 'hospital/patient/view_prescription.html', {'prescription': prescription})
# ======================================================
# Public Views
# ======================================================
def home(request):
    departments = Department.objects.all()[:8]
    doctors = Doctor.objects.select_related('user', 'department').all()[:4]
    testimonials = Feedback.objects.select_related('patient').order_by('-rating')[:3]
    return render(request, 'hospital/index.html', {
        'departments': departments,
        'doctors': doctors,
        'testimonials': testimonials
    })

def book_appointment(request):
    departments = Department.objects.all()

    if request.method == "POST":
        first_name = request.POST.get("first_name")
        middle_name = request.POST.get("middle_name")
        last_name = request.POST.get("last_name")
        dob = request.POST.get("dob")
        gender = request.POST.get("gender")
        blood_group = request.POST.get("blood_group")
        contact = request.POST.get("contact")
        email = request.POST.get("email")
        address = request.POST.get("address")
        department_id = request.POST.get("department")
        symptoms = request.POST.get("symptoms")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        appointment_date = request.POST.get("appointment_date")
        appointment_time = request.POST.get("appointment_time")

        # Password check
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("book_appointment")

        # Check if user already exists
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "username": email,
                "first_name": first_name,
                "last_name": last_name,
                "role": "patient",
                "password": make_password(password)
            }
        )

        if not created:
            messages.info(request, "Email already registered. Booking appointment for existing account.")

        # Get or create patient profile
        patient, _ = Patient.objects.get_or_create(
            user=user,
            defaults={
                "age": 0,  # optional: calculate from DOB
                "gender": gender,
                "blood_group": blood_group
            }
        )

        # Convert date/time
        now = datetime.now()
        if appointment_date:
            appointment_date = datetime.strptime(appointment_date, "%Y-%m-%d").date()
        else:
            appointment_date = now.date()

        if appointment_time:
            appointment_time = datetime.strptime(appointment_time, "%H:%M").time()
        else:
            appointment_time = now.time()

        # Check duplicate appointment for same patient, doctor, date & time
        department = Department.objects.get(id=department_id)
        duplicate = Appointment.objects.filter(
            patient=patient,
            department=department,
            appointment_date=appointment_date,
            appointment_time=appointment_time
        ).exists()

        if duplicate:
            messages.error(request, "You already have an appointment for this department at the selected date & time.")
            return redirect("book_appointment")

        # Create appointment
        Appointment.objects.create(
            patient=patient,
            department=department,
            first_name=first_name,
            middle_name=middle_name,
            last_name=last_name,
            dob=dob,
            gender=gender,
            blood_group=blood_group,
            contact=contact,
            email=email,
            address=address,
            symptoms=symptoms,
            appointment_date=appointment_date,
            appointment_time=appointment_time
        )

        messages.success(request, "Appointment booked successfully!")
        return redirect("login" if created else "patient_dashboard")

    return render(request, "hospital/book_appointment.html", {"departments": departments})

def appointment_success(request):
    return render(request, 'hospital/appointment_success.html')

def view_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    return render(request, 'hospital/view_appointment.html', {'appointment': appointment})

@login_required
def add_appointment(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('manage_appointments')
    else:
        form = AppointmentForm()
    return render(request, 'hospital/admin/add_appointment.html', {'form': form})

# # Admin - Add Doctor
# @login_required
# @user_passes_test(is_admin)
# def add_doctor(request):
#     if request.method == "POST":
#         form = DoctorForm(request.POST, request.FILES)
#         user_form = UserForm(request.POST)
#         if form.is_valid() and user_form.is_valid():
#             user = user_form.save(commit=False)
#             user.set_password(user.password)  # hash password
#             user.is_staff = True
#             user.save()
#             doctor = form.save(commit=False)
#             doctor.user = user
#             doctor.save()
#             return redirect('manage_doctors')
#     else:
#         form = DoctorForm()
#         user_form = UserForm()
#     return render(request, "hospital/add_doctor.html", {"form": form, "user_form": user_form})


# Admin - Edit Doctor
# @login_required
# @user_passes_test(is_admin)
# def edit_doctor(request, doctor_id):
#     doctor = get_object_or_404(Doctor, id=doctor_id)
#     user = doctor.user
#     if request.method == "POST":
#         form = DoctorForm(request.POST, request.FILES, instance=doctor)
#         user_form = UserForm(request.POST, instance=user)
#         if form.is_valid() and user_form.is_valid():
#             user_form.save()
#             form.save()
#             return redirect('manage_doctors')
#     else:
#         form = DoctorForm(instance=doctor)
#         user_form = UserForm(instance=user)
#     return render(request, "hospital/edit_doctor.html", {"form": form, "user_form": user_form, "doctor": doctor})

# def patient_login(request):
#     if request.method == 'POST':
#         email = request.POST.get('email').strip()
#         password = request.POST.get('password').strip()

#         # Authenticate using email instead of username
#         try:
#             user = User.objects.get(email=email)
#         except User.DoesNotExist:
#             user = None

#         if user:
#             user = authenticate(request, username=user.username, password=password)
#             if user is not None and user.role == 'patient':
#                 login(request, user)
#                 return redirect('patient_dashboard')
#             else:
#                 messages.error(request, "Invalid password or not a patient account.")
#         else:
#             messages.error(request, "No account found with this email.")

#     return render(request, 'hospital/login.html')

# # @login_required
# @user_passes_test(is_doctor)
# def doctor_update_appointment_status(request, appointment_id, status):
#     appointment = get_object_or_404(Appointment, id=appointment_id)

#     if status not in ['approved', 'cancelled', 'denied']:
#         messages.error(request, "Invalid status")
#         return redirect('doctor_dashboard')

#     appointment.status = status
#     if status == 'denied':
#         appointment.doctor = None  # Free the appointment
#     appointment.save()

#     if status == 'denied':
#         messages.warning(request, f"Appointment for {appointment.first_name} {appointment.last_name} has been denied. Admin will reassign another doctor.")
#     else:
#         messages.success(request, f"Appointment status updated to {appointment.get_status_display}.")

#     return redirect('doctor_dashboard')

# @login_required
# @user_passes_test(is_admin)
# def admin_update_appointment_status(request, appointment_id, status):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
#     if status not in ['pending', 'approved', 'rejected', 'completed']:
#         messages.error(request, "Invalid status")
#         return redirect('manage_appointments')

#     appointment.status = status
#     appointment.save()
#     messages.success(request, f"Appointment {appointment_id} status updated to {status}.")
#     return redirect('manage_appointments')

@login_required
@user_passes_test(is_admin)
def reassign_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    # Only allow if appointment was denied
    if appointment.status != 'denied':
        messages.error(request, "This appointment cannot be reassigned.")
        return redirect('assign_appointments')
    if request.method == "POST":
        doctor_id = request.POST.get("doctor")
        if not doctor_id:
            messages.error(request, "Please select a doctor to assign.")
            return redirect('reassign_appointment', appointment_id=appointment.id)

        doctor = get_object_or_404(Doctor, id=doctor_id)
        appointment.doctor = doctor
        appointment.status = "approved"
        appointment.save()
        messages.success(request, f"Doctor reassigned to {appointment.first_name} {appointment.last_name} successfully.")
        return redirect('assign_appointments')
    doctors = Doctor.objects.all()
    return render(request, "hospital/admin/reassign_appointment.html", {
        "appointment": appointment,
        "doctors": doctors,
    })
# -----------------------
# Doctor Dashboard
# -----------------------
@login_required
@user_passes_test(is_doctor)
def doctor_dashboard(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    today = timezone.now().date()
    # Today's appointments (assigned)
    today_appointments = Appointment.objects.filter(
        doctor=doctor,
        appointment_date=today,
        status__in=['pending', 'approved']
    ).order_by("appointment_time")
    # Upcoming appointments (assigned)
    upcoming_appointments = Appointment.objects.filter(
        doctor=doctor,
        appointment_date__gt=today,
        status__in=['pending', 'approved']
    ).order_by("appointment_date", "appointment_time")
    return render(request, "hospital/doctor/dashboard.html", {
        "doctor": doctor,
        "today_appointments": today_appointments,
        "upcoming_appointments": upcoming_appointments,
    })

# Approve Appointment
@login_required
@user_passes_test(is_doctor)
def doctor_approve_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor__user=request.user)
    appointment.status = "approved"
    appointment.doctor_reason = None
    appointment.save()
    return redirect("doctor_dashboard")

# Reject Appointment (with reason)
@login_required
@user_passes_test(is_doctor)
def doctor_reject_appointment(request):
    if request.method == "POST":
        appointment_id = request.POST.get("appointment_id")
        reason = request.POST.get("reason")
        appointment = get_object_or_404(Appointment, id=appointment_id, doctor__user=request.user)
        # Set status to 'reschedule_requested' and save reason
        appointment.status = "reschedule_requested"
        appointment.doctor_reason = reason
        appointment.save()
        messages.warning(request, "Appointment rejected and sent for rescheduling.")
    return redirect("doctor_dashboard")

@login_required
@user_passes_test(is_doctor, login_url="login")
def doctor_update_appointment_status(request, appointment_id, status):
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor__user=request.user)
    if status == "approve":
        appointment.status = "approved"
        appointment.doctor_reason = None
        appointment.save()
        messages.success(request, "Appointment approved successfully.")
    elif status == "deny":
        reason = request.POST.get("reason", "Doctor denied, needs reschedule")  
        appointment.status = "rejected"   # use model choice
        appointment.doctor_reason = reason
        appointment.save()
        messages.warning(request, f"You denied the appointment. Reason: {reason}")
    elif status == "complete":
        appointment.status = "completed"
        appointment.save()
        messages.info(request, "Appointment marked as completed.")
    return redirect("doctor_dashboard")
# -----------------------
# Admin Dashboard
# -----------------------
# @login_required
# def admin_dashboard(request):
#     if not request.user.is_superuser:
#         return redirect("login")  # block non-admins

#     # fetch stats
#     stats = {
#         "total_patients": Patient.objects.count(),
#         "total_doctors": Doctor.objects.count(),
#         "total_appointments": Appointment.objects.count(),
#         "total_departments": Department.objects.count(),
#     }

#     recent_appointments = Appointment.objects.order_by("-created_at")[:5]
#     recent_feedbacks = Feedback.objects.order_by("-created_at")[:5]
#     reschedule_appointments = Appointment.objects.filter(status="pending", doctor_reason__isnull=False)

#     doctors = Doctor.objects.all()

#     return render(request, "hospital/admin/dashboard.html", {
#         "stats": stats,
#         "recent_appointments": recent_appointments,
#         "recent_feedbacks": recent_feedbacks,
#         "reschedule_appointments": reschedule_appointments,
#         "doctors": doctors,
#     })

@login_required
@user_passes_test(is_admin)
def manage_appointments(request):
    appointments = Appointment.objects.all().order_by('-appointment_date', '-appointment_time')
    context = {
        'appointments': appointments,
    }
    return render(request, 'hospital/admin/appointments.html', context)

@login_required
@user_passes_test(is_admin)
def admin_reschedule_decision(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == "POST":
        decision = request.POST.get("decision")
        if decision == "accept":
            doctor_id = request.POST.get("doctor")
            if doctor_id:
                doctor = get_object_or_404(Doctor, id=doctor_id)
                appointment.doctor = doctor
                appointment.status = "pending_doctor"   # wait for doctor approval
                appointment.doctor_reason = None        # clear old rejection reason if any
                appointment.save()
                messages.success(request, "Appointment sent to doctor for approval.")
        elif decision == "reject":
            appointment.status = "cancelled"   # don’t delete, keep record
            appointment.save()
            messages.success(request, "Appointment cancelled successfully.")
        return redirect("manage_appointments")
    return redirect("manage_appointments")

def admin_update_appointment_status(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)  
    if request.method == "POST":
        status = request.POST.get("status")
        appointment.appointment_date = request.POST.get("appointment_date")
        appointment.appointment_time = request.POST.get("appointment_time")
        appointment.status = status
        appointment.save()
        # If admin marks as completed, create random prescription
        if status == "completed":
            # Only create prescription if none exists yet
            if not Prescription.objects.filter(appointment=appointment).exists():
                random_meds = ", ".join(random.sample(MEDICINES, k=2))  # Pick 2 random medicines
                random_instr = ", ".join(random.sample(INSTRUCTIONS, k=2))  # Pick 2 random instructions
                Prescription.objects.create(
                    appointment=appointment,
                    doctor=appointment.doctor,
                    patient=appointment.patient,
                    diagnosis="General Checkup",
                    medicines=random_meds,
                    instructions=random_instr
                )
                messages.success(request, "Appointment marked completed and prescription generated.")
        else:
            messages.success(request, "Appointment updated successfully.")    
    return redirect("manage_appointments")

@login_required
@user_passes_test(is_admin)
def reject_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    # Delete the appointment completely
    appointment.delete()
    messages.warning(request, "Appointment has been rejected and removed successfully.")
    return redirect('admin_dashboard')

@login_required
@user_passes_test(is_admin)
def manage_doctors(request):
    doctors = Doctor.objects.select_related('user', 'department').all()
    return render(request, 'hospital/admin/manage_doctors.html', {'doctors': doctors})

@login_required
@user_passes_test(is_admin)
def add_doctor(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('add_doctor')
        user = User.objects.create_user(username=username, password=password, role='doctor')
        Doctor.objects.create(
            user=user,
            department_id=request.POST.get('department'),
            qualification=request.POST.get('qualification'),
            experience=request.POST.get('experience'),
            availability=request.POST.get('availability'),
            bio=request.POST.get('bio'),
            photo=request.FILES.get('photo')
        )
        messages.success(request, "Doctor added successfully")
        return redirect('manage_doctors')

    departments = Department.objects.all()
    return render(request, 'hospital/admin/add_doctor.html', {'departments': departments})

def edit_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == "POST":
        form = DoctorForm(request.POST, request.FILES, instance=doctor)
        if form.is_valid():
            form.save()
            return redirect('manage_doctors')
    else:
        form = DoctorForm(instance=doctor)
    return render(request, 'hospital/admin/edit_doctor.html', {'form': form, 'doctor': doctor})

@login_required
@user_passes_test(is_admin)
def delete_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    user = doctor.user
    if request.method == "POST":
        doctor.delete()
        user.delete()
        messages.success(request, f"Doctor {user.get_full_name()} deleted successfully.")
        return redirect('manage_doctors')
    return redirect('manage_doctors')

@login_required
def doctor_edit_profile(request):
    doctor = get_object_or_404(Doctor, user=request.user)  # safer than request.user.doctor_profile
    if request.method == "POST":
        form = DoctorForm(request.POST, request.FILES, instance=doctor)
        if form.is_valid():
            form.save()
            return redirect("doctor_dashboard")
    else:
        form = DoctorForm(instance=doctor)
    return render(request, "hospital/doctor/edit_profile.html", {"form": form})

@login_required
def doctor_change_password(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # keep logged in
            return redirect("doctor_dashboard")
    else:
        form = PasswordChangeForm(request.user)
    return render(request, "hospital/doctor/change_password.html", {"form": form})