from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Authentication
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register, name='register'),
    #navbar
    path("about/", views.about, name="about"),
    path('gallery/', views.gallery, name='gallery'),
    path("know-more/", views.know_more, name="know_more"),
    path("know-ent/", views.know_ent, name="know_ent"),
    path("know-eye/", views.know_eye, name="know_eye"),
    path("pharmacy/", views.know_pharmacy, name="know_pharmacy"),
    path("lab/", views.know_lab, name="know_lab"),
    path("icu/", views.know_icu, name="know_icu"),
    path("ambulance/", views.know_ambulance, name="know_ambulance"),

    # Admin URLs
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/assign-appointments/', views.assign_appointments, name='assign_appointments'),
    path('admin/appointments/', views.manage_appointments, name='manage_appointments'),
    path('admin/appointments/add/', views.add_appointment, name='add_appointment'),
    path('admin/update-appointment/<int:appointment_id>/', views.admin_update_appointment_status, name='admin_update_appointment_status'),
# Admin appointment reject
    path('admin/appointments/reject/<int:appointment_id>/', views.reject_appointment, name='reject_appointment'),

    # Doctors Management
    path("admin/doctors/", views.manage_doctors, name="manage_doctors"),
    path("admin/doctors/add/", views.add_doctor, name="add_doctor"),
    path("admin/doctors/edit/<int:doctor_id>/", views.edit_doctor, name="edit_doctor"),
    path("admin/doctors/delete/<int:doctor_id>/", views.delete_doctor, name="delete_doctor"),
    path("doctor/edit-profile/", views.doctor_edit_profile, name="doctor_edit_profile"),
    path("doctor/change-password/", views.doctor_change_password, name="doctor_change_password"),
    # Departments Management
    path('admin/departments/', views.manage_departments, name='manage_departments'),
    path('admin/departments/edit/<int:dept_id>/', views.edit_department, name='edit_department'),
    path('admin/departments/delete/<int:dept_id>/', views.delete_department, name='delete_department'),

    # Patients Management
    path('admin/patients/', views.manage_patients, name='manage_patients'),
    path('admin/patient/<int:pk>/edit/', views.edit_patient, name='edit_patient'),
    path('admin/patient/<int:pk>/delete/', views.delete_patient, name='delete_patient'),
    path('admin/patient/<int:pk>/view/', views.view_patient, name='view_patient'),

    # Users Management
    path('admin/user/<int:user_id>/edit/', views.edit_user, name='edit_user'),
    path('admin/user/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('admin/user/<int:user_id>/terminate/', views.terminate_user, name='terminate_user'),

    # Admin appointment actions (Reschedule / Reject)
    path('admin/reschedule-decision/<int:appointment_id>/', views.admin_reschedule_decision, name='admin_reschedule_decision'),

    # Doctor URLs
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('doctor/appointments/', views.doctor_appointments, name='doctor_appointments'),
    path('doctor/prescription/<int:appointment_id>/', views.create_prescription, name='create_prescription'),
    path('doctor/appointments/<int:appointment_id>/<str:status>/', views.update_appointment_status, name='update_appointment_status'),
#     path('doctor/deny/', views.doctor_deny_appointment, name='doctor_deny_appointment'),
    path('doctor/appointment/approve/<int:appointment_id>/', views.doctor_approve_appointment, name='doctor_approve_appointment'),
    path('doctor/appointment/reject/', views.doctor_reject_appointment, name='doctor_reject_appointment'),
    path('doctor/add-prescription/<int:appointment_id>/', 
         views.doctor_add_prescription, 
         name='doctor_add_prescription'),
    # Staff URLs
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/add/', views.add_staff, name='add_staff'),
    path('staff/edit/<int:user_id>/', views.edit_staff, name='edit_staff'),
    path('staff/delete/<int:user_id>/', views.delete_staff, name='delete_staff'),
    path('staff/profile/', views.staff_profile, name='staff_profile'),
    path('admin/staff/', views.manage_staff, name='manage_staff'),
    # Patient URLs
    path('patient/dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('patient/prescriptions/', views.patient_prescriptions, name='patient_prescriptions'),
    path('patient/prescriptions/', views.view_prescription, name='view_prescription'),

    # Public URLs
    path('', views.home, name='home'),
    path('book-appointment/', views.book_appointment, name='book_appointment'),
    path('appointment-success/', views.appointment_success, name='appointment_success'),
    path('appointment/<int:appointment_id>/', views.view_appointment, name='view_appointment'),

    # Password Reset
    path('forgot-password/',
         auth_views.PasswordResetView.as_view(template_name='hospital/forgot_password.html'),
         name='password_reset'),
    path('forgot-password/done/',
         auth_views.PasswordResetDoneView.as_view(template_name='hospital/forgot_password.html'),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(template_name='hospital/forgot_password.html'),
         name='password_reset_confirm'),
    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(template_name='hospital/forgot_password.html'),
         name='password_reset_complete'),
]
