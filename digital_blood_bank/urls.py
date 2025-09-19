from django.contrib import admin
from django.urls import path
from bloodbank.views import *

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    path('admin_login/', admin_login, name='admin_login'),
    path('admin_dashboard/', admin_dashboard, name='admin_dashboard'),
     path('donors/filter/', donor_filter_dashboard, name='donor_filter_dashboard'),


    # Home & Donor Core
    path('', index, name='index'),
    path('register/', donor_registration, name='donor_register'),
    path('donor/login/', donor_login, name='donor_login'),
    path('logout/', log_out, name='logout'),
    path('donor/dashboard/', donor_dashboard, name='donor_dashboard'),
    path('donor/profile/', donor_profile, name='donor_profile'),
    path('edit_profile/', edit_profile, name='edit_profile'),
    path('donors/group/<str:group>/', donor_by_group, name='donor_by_group'),


    # Eligibility & Search
    path('donor/eligibility/', check_eligibility, name='eligibility'),
    path('search/', search_donor, name='search_donor'),

    # Blood Request
    path('request/', blood_request_view, name='blood_request'),
    path('thank-you/', thank_you_view, name='thank_you'),
    path('request-status/', request_status, name='request_status'),
    path('request/<int:request_id>/accept/', accept_request, name='accept_request'),
    path('request/<int:request_id>/reject/', reject_request, name='reject_request'),
    path('donor/request-status/', donor_request_status, name='donor_request_status'),

    # Donor Approval
    path('all-donors/', all_donors, name='all_donors'),
    path('donor/accept/<int:donor_id>/', accept_donor, name='accept_donor'),
    path('donor/delete/<int:donor_id>/', delete_donor, name='delete_donor'),

    # Donation History
    path('donation-history/', donation_history, name='donation_history'),

    # Password Reset
    path('forgot-password/', forgot_password, name='forgot_password'),
    path('reset-password/<uidb64>/<token>/', reset_password, name='reset_password'),

    # ✅ Real-Time Donor Location API
    path('api/update-location/', update_location, name='update_location'),
    path('api/donor-locations/', donor_locations, name='donor_locations'),

    # ✅ Donor Map View
    path('map/', donor_map, name='donor_map'),

    # Feedback
   
    path('feedback/', feedback_view, name='feedback'),
 
   


]
