from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


# -------------------------
# Custom User Model
# -------------------------
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
        ('receptionist', 'Receptionist'),
        ('staff', 'Staff'),
        ('patient', 'Patient'),
    )
    
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        blank=True,
        null=True
    )
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True, null=True)
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

# -------------------------
# Department Model
# -------------------------
class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.name


# -------------------------
# Doctor Model
# -------------------------
class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    qualification = models.CharField(max_length=100)
    experience = models.CharField(max_length=50)
    availability = models.CharField(max_length=255, blank=True, null=True, default="Available")
    photo = models.ImageField(upload_to='doctors/', blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name()}"
# -------------------------
# Patient Model
# -------------------------
class Patient(models.Model):
    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    )  
    BLOOD_GROUP_CHOICES = (
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    age = models.IntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES, blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} (Patient)"

# -------------------------
# Appointment Model
# -------------------------
class Appointment(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    dob = models.DateField()
    gender = models.CharField(max_length=10)
    blood_group = models.CharField(max_length=10)
    contact = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    symptoms = models.TextField()
    
    appointment_date = models.DateField(null=True, blank=True)
    appointment_time = models.TimeField(null=True, blank=True)

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
        ("reschedule_requested", "Reschedule Requested"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    doctor_reason = models.TextField(null=True, blank=True)
    admin_reviewed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('patient', 'doctor', 'appointment_date', 'appointment_time')
        ordering = ['-appointment_date', '-appointment_time']

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.department.name}"

# -------------------------
# Prescription Model
# -------------------------
class Prescription(models.Model):
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    diagnosis = models.TextField()
    medicines = models.TextField()
    instructions = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)    
    def __str__(self):
        return f"Prescription #{self.id} for {self.patient.user.get_full_name()}"
# -------------------------
# Feedback Model
# -------------------------
class Feedback(models.Model):
    RATING_CHOICES = (
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars'),
    )    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    message = models.TextField()
    rating = models.IntegerField(choices=RATING_CHOICES)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"Feedback from {self.patient.user.get_full_name()}"
# -------------------------
# Hospital Image Model
# -------------------------
class HospitalImage(models.Model):
    title = models.CharField(max_length=100)
    image_path = models.ImageField(upload_to='gallery/')
    uploaded_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.title
# -------------------------
# Staff Model
# -------------------------
class Staff(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=50)  
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.role})"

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
