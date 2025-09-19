from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import datetime, timedelta
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.conf import settings
from django.http import JsonResponse
from .models import *
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Donor, BloodRequest
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Feedback


User = get_user_model()

# --- Core Views ---

def index(request):
    
    blood_group_counts = Donor.objects.filter(status='accepted') \
        .values('blood_group') \
        .annotate(count=Count('id')) \
        .order_by('blood_group')
        
    feedbacks = Feedback.objects.all().order_by('-id')

    return render(request, 'index.html', {'blood_group_counts': blood_group_counts,'feedbacks': feedbacks,})


def donor_by_group(request, group):
    donors = Donor.objects.filter(blood_group=group)
    return render(request, 'donor_by_group.html', {'group': group, 'donors': donors})

def check_eligibility(request):
    if request.method == "POST":
        age = int(request.POST.get("age", 0))
        weight = int(request.POST.get("weight", 0))
        illness = request.POST.get("illness")
        recent_surgery_tattoo = request.POST.get("recent_surgery_tattoo")
       

        if age < 18 or age > 65:
            result = "❌ You must be between 18 and 65 years old."
        elif weight < 50:
            result = "❌ You must weigh at least 50 kg."
        elif illness == "yes":
            result = "❌ Donors with major illness are not eligible."
        elif recent_surgery_tattoo == "yes":
            result = "❌ Donors with surgery or tattoo in last 6 months are not eligible."
        else:
            return redirect(f"{reverse('donor_register')}?age={age}&weight={weight}&illness={illness}")

        return render(request, "eligibility.html", {
            "result": result,
            "eligible": False,
            "age": age, "weight": weight, "illness": illness,"recent_surgery_tattoo": recent_surgery_tattoo,
        })

    return render(request, "eligibility.html")

# --- Donor Registration, Login, Profile ---
    
def donor_registration(request):
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']
    error = ""
    if request.method == 'POST':
        firstname = request.POST['firstname']
        lastname = request.POST['lastname']
        email = request.POST['email']
        password = request.POST['password']
        phone = request.POST['phone']
        blood_group = request.POST['blood_group']
        location = request.POST['location']
        age = request.POST.get('age') or None
        weight = request.POST.get('weight') or None
        illness = request.POST.get('illness') or ''
        last_donation_date_str = request.POST.get('last_donation_date') or None
        recent_surgery_tattoo = request.POST.get('recent_surgery_tattoo') or 'no'  # default 'no'

        try:
            user = User.objects.create_user(
                username=email,
                email=email,
                first_name=firstname,
                last_name=lastname,
                password=password
            )

            # Parse last_donation_date string to date object
            last_donation_date = None
            if last_donation_date_str:
                try:
                    last_donation_date = datetime.strptime(last_donation_date_str, '%Y-%m-%d').date()
                except ValueError:
                    last_donation_date = None

            Donor.objects.create(
                user=user,
                phone=phone,
                blood_group=blood_group,
                location=location,
                age=int(age) if age else None,
                weight=int(weight) if weight else None,
                illness=illness,
                last_donation_date=last_donation_date,
                recent_surgery_tattoo=recent_surgery_tattoo  
            )
            error = "no"
        except Exception as e:
            error = "yes"
            print("Error during donor registration:", e)

    return render(request, 'donor_registration.html', locals())


def donor_login(request):
    error = ""
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(username=email, password=password)
        if user is not None:
            login(request, user)
            error = "no"
        else:
            error = "yes"
    return render(request, 'donor_login.html', locals())

def log_out(request):
    logout(request)
    return redirect('index')

@login_required
def donor_dashboard(request):
    return render(request, 'donor_dashboard.html')

@login_required
def donor_profile(request):
    user = request.user
    donor = get_object_or_404(Donor, user=user)
    error = ""
    if request.method == 'POST':
        user.first_name = request.POST['firstname']
        user.last_name = request.POST['lastname']
        user.email = request.POST['email']
        donor.phone = request.POST['phone']
        donor.blood_group = request.POST['blood_group']
        donor.location = request.POST['location']
        donor.age = request.POST.get('age') or None
        donor.weight = request.POST.get('weight') or None
        donor.illness = request.POST.get('illness')
        donor.recent_surgery_tattoo = request.POST.get('recent_surgery_tattoo') or 'no'

        # Parse last_donation_date if provided
        last_donation_date_str = request.POST.get('last_donation_date') or None
        if last_donation_date_str:
            try:
                donor.last_donation_date = datetime.strptime(last_donation_date_str, '%Y-%m-%d').date()
            except ValueError:
                donor.last_donation_date = None
        else:
            donor.last_donation_date = None
       
        try:
            user.save()
            donor.save()
            error = "no"
        except:
            error = "yes"
    return render(request, 'donor_profile.html', locals())


@login_required
def edit_profile(request):
    user = request.user
    donor = get_object_or_404(Donor, user=user)
    error = ""

    if request.method == 'POST':
        user.first_name = request.POST['firstname']
        user.last_name = request.POST['lastname']
        user.email = request.POST['email']

        donor.phone = request.POST['phone']
        donor.blood_group = request.POST['blood_group']
        donor.location = request.POST['location']
        donor.age = request.POST.get('age') or None
        donor.weight = request.POST.get('weight') or None
        donor.illness = request.POST.get('illness')
        donor.recent_surgery_tattoo = request.POST.get('recent_surgery_tattoo') or 'no'
        last_donation_str = request.POST.get('last_donation_date')
        if last_donation_str:
            try:
                donor.last_donation_date = datetime.strptime(last_donation_str, '%Y-%m-%d').date()
            except ValueError:
                donor.last_donation_date = None  
        else:
            donor.last_donation_date = None

        try:
            user.save()
            donor.save()
            error = "no"
        except:
            error = "yes"

    return render(request, 'edit_profile.html', locals())

# --- Donor Search & Request ---

def search_donor(request):
    if request.method == 'POST':
        blood_group = request.POST.get('blood_group')
        location = request.POST.get('location')
        donors = Donor.objects.filter(blood_group=blood_group, location__icontains=location)
        return render(request, 'search_result.html', {'donors': donors})
    return render(request, 'search.html')

def find_eligible_donors(blood_group, location):
    three_months_ago = datetime.now().date() - timedelta(days=90)
    return Donor.objects.filter(
        blood_group=blood_group,
        location__icontains=location,
        status='accepted'
    ).filter(
        Q(last_donation_date__lte=three_months_ago) | Q(last_donation_date__isnull=True)
    )


def blood_request_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('firstname')
        last_name = request.POST.get('lastname')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        blood_group = request.POST.get('blood_group')
        city = request.POST.get('city')
        hospital = request.POST.get('hospital')
        required_date = request.POST.get('required_date')
        reason = request.POST.get('reason')

        if not all([first_name, last_name, email, phone, blood_group, city, hospital, required_date]):
            messages.error(request, "All required fields must be filled.")
            return redirect('blood_request')

        blood_request = BloodRequest.objects.create(
            user=request.user if request.user.is_authenticated else None,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            blood_group=blood_group,
            city=city,
            hospital=hospital,
            required_date=required_date,
            reason=reason,
            status='Pending'
        )
        

        # ✅ Notify the requester
        try:
            send_mail(
                subject='✅ Blood Request Submitted',
                message=(
                    f"Dear {first_name},\n\n"
                    f"Your request for blood ({blood_group}) at {hospital}, {city} has been recorded.\n"
                    f"We are reaching out to eligible donors.\n\n"
                    f"Digital Blood Bank"
                ),
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[email],
                fail_silently=False
            )
        except Exception as e:
            print(f"❌ Error notifying requester: {e}")

        # ✅ Notify eligible donors
        eligible_donors = find_eligible_donors(blood_group, city)
        for donor in eligible_donors:
            if donor.user.email:
                try:
                    send_mail(
                        subject='🩸 Blood Request Match',
                        message=(
                            f"Dear {donor.user.get_full_name()},\n\n"
                            f"A new blood request matches your profile:\n"
                            f"Blood Group: {blood_group}\n"
                            f"City: {city}\n"
                            f"Hospital: {hospital}\n"
                            f"Requester: {first_name} {last_name}\n"
                            f"Phone: {phone}\n"
                            f"Required Date: {required_date}\n\n"
                            f"Please consider donating if available.\n\n"
                            f"Thank you,\nDigital Blood Bank"
                        ),
                        from_email=settings.EMAIL_HOST_USER,
                        recipient_list=[donor.user.email],
                        fail_silently=False
                    )
                    print(f"✅ Email sent to donor: {donor.user.email}")
                except Exception as e:
                    print(f"❌ Error sending email to {donor.user.email}: {e}")

        return redirect('thank_you') 

    return render(request, 'blood_request.html')
def thank_you_view(request):
        return render(request, 'thank_you.html')
def thank_you_view(request):
    return render(request, 'thank_you.html')



@login_required
def accept_request(request, request_id):
    req = get_object_or_404(BloodRequest, id=request_id)
    req.status = 'Accepted'
    req.save()

    eligible_donors = find_eligible_donors(req.blood_group, req.city)
    print(f"🔍 Total eligible donors found: {eligible_donors.count()}")

    for donor in eligible_donors:
        user = donor.user
        if user and user.email:
            try:
                send_mail(
                    subject="🩸 Blood Request Match Found",
                    message=(
                        f"Dear {user.get_full_name()},\n\n"
                        f"A blood request for {req.blood_group} was made in {req.city}.\n"
                        f"Hospital: {req.hospital}\n"
                        f"Required Date: {req.required_date}\n"
                        f"Please consider donating if you're available.\n"
                        f"\n- Digital Blood Bank Team"
                    ),
                    from_email=settings.EMAIL_HOST_USER,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                print(f"✅ Email sent to: {user.email}")
            except Exception as e:
                print(f"❌ Failed to send email to {user.email} | Error: {e}")
        else:
            print(f"⚠️ Donor email not found for donor ID {donor.id}")

    try:
        send_mail(
            subject='✅ Your Blood Request Was Accepted',
            message=(
                f"Dear {req.first_name},\n\n"
                f"Your blood request for {req.blood_group} has been accepted and shared with eligible donors.\n"
                f"We hope you receive help soon.\n\n"
                f"- Digital Blood Bank Team"
            ),
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[req.email],
            fail_silently=False,
        )
        print(f"📩 Notification email sent to requester: {req.email}")
    except Exception as e:
        print(f"❌ Failed to notify requester {req.email} | Error: {e}")

    messages.success(request, f"✅ Request accepted and emails sent to eligible donors.")
    return redirect('request_status')



# --- Admin Views ---

def admin_login(request):
    error = ""
    if request.method == 'POST':
        user = authenticate(username=request.POST['username'], password=request.POST['password'])
        if user and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        messages.error(request, "Invalid or unauthorized login.")
    return render(request, 'admin_login.html', locals())

@login_required
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')

@login_required
def all_donors(request):
    donors = Donor.objects.filter(status='pending').order_by('user')
    return render(request, 'all_donor.html', {'donors': donors})

def accept_donor(request, donor_id):
    donor = get_object_or_404(Donor, id=donor_id)
    donor.status = 'accepted'
    donor.save()
    return redirect('all_donors')

def delete_donor(request, donor_id):
    donor = get_object_or_404(Donor, id=donor_id)
    donor.status = 'rejected'
    donor.save()
    return redirect('all_donors')



def donor_filter_dashboard(request):
    donors = Donor.objects.select_related('user').all()

    # Get filter parameters
    search_query = request.GET.get('search', '').strip()
    blood_group = request.GET.get('blood_group', '').strip()
    location = request.GET.get('location', '').strip()
    status = request.GET.get('status', '').strip()
    

    # Search filter using Q objects
    if search_query:
        donors = donors.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    if blood_group:
        donors = donors.filter(blood_group=blood_group)

    if location:
        donors = donors.filter(location__icontains=location)

    if status:
        donors = donors.filter(status__iexact=status)

    
    # Sort alphabetically
    donors = donors.order_by('user__first_name', 'user__last_name')

    # List of blood groups to pass to template
    blood_groups = ['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']

    # Pass everything to the template
    context = {
        'donors': donors,
        'blood_groups': blood_groups,
    }

    return render(request, 'donor_filter_dashboard.html', context)



# --- Blood Request Status ---

@login_required
def request_status(request):
    requests = BloodRequest.objects.filter(status='Pending')
    return render(request, 'request_status.html', {'requests': requests})


def reject_request(request, request_id):
    req = get_object_or_404(BloodRequest, id=request_id)
    req.status = 'Rejected'
    req.save()
    send_mail('Your Blood Request has been Rejected', f'Dear {req.first_name}, your blood request for {req.blood_group} has been rejected.', 'donateblood102512@gmail.com', [req.email], fail_silently=False)
    messages.error(request, f"Request rejected and email sent to {req.email}.")
    return redirect('request_status')

# --- Donor's Personal Request History ---

@login_required
def donor_request_status(request):
    requests = BloodRequest.objects.filter(Q(user=request.user) | Q(email=request.user.email)).order_by('-submitted_at')
    BloodRequest.objects.filter(user__isnull=True, email=request.user.email).update(user=request.user)
    return render(request, 'donor_request_status.html', {'requests': requests})

@login_required
def donation_history(request):
    donations = Donation.objects.filter(donor=request.user).order_by('-date')
    return render(request, 'donation_history.html', {'donations': donations})

# --- Forgot & Reset Password ---

def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        try:
            user = User.objects.get(email__iexact=email)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_link = f"{settings.SITE_DOMAIN}/reset-password/{uid}/{token}/"
            send_mail('Password Reset Request', f'Click here to reset your password:\n\n{reset_link}', 'noreply@yourdomain.com', [email], fail_silently=False)
            return render(request, 'forgot_password.html', {'message': '✅ A password reset link has been sent.'})
        except User.DoesNotExist:
            return render(request, 'forgot_password.html', {'error': '❌ No user found with this email.'})
    return render(request, 'forgot_password.html')

def reset_password(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
        if not default_token_generator.check_token(user, token):
            return render(request, 'reset_password.html', {'validlink': False, 'error': '❌ Invalid token.'})
        if request.method == 'POST':
            new = request.POST['new_password']
            confirm = request.POST['confirm_password']
            if new == confirm:
                user.set_password(new)
                user.save()
                messages.success(request, '✅ Password reset successful.')
                return redirect('donor_login')
            messages.error(request, '❌ Passwords do not match.')
        return render(request, 'reset_password.html', {'validlink': True})
    except:
        return render(request, 'reset_password.html', {'validlink': False, 'error': '❌ Invalid reset link.'})

# --- API for Real-Time Location Update ---

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_location(request):
    try:
        donor = Donor.objects.get(user=request.user)
        donor.latitude = request.data.get('latitude')
        donor.longitude = request.data.get('longitude')
        donor.save()
        return Response({'status': 'Location updated'}, status=200)
    except Donor.DoesNotExist:
        return Response({'error': 'Donor not found'}, status=404)

# --- API to Provide All Donor Locations for Map View ---

def donor_locations(request):
    donors = Donor.objects.filter(latitude__isnull=False, longitude__isnull=False)
    data = [{
        "name": donor.user.get_full_name(),
        "lat": donor.latitude,
        "lng": donor.longitude,
        "blood_group": donor.blood_group,
        "location": donor.location,
    } for donor in donors]
    return JsonResponse(data, safe=False)

# --- View to Render the Donor Map Template ---

def donor_map(request):
    return render(request, 'map.html')

# --- Feedback ---
def feedback_view(request):
    if request.method == "POST":
        name = request.POST.get('name')
        location = request.POST.get('location', '')  
        message = request.POST.get('message')

        if name and message:
            try:
                Feedback.objects.create(name=name, location=location, message=message)
                messages.success(request, "Thank you for your feedback!")
                return redirect('feedback')  
            except Exception as e:
                messages.error(request, f"Failed to submit feedback: {e}")
        else:
            messages.error(request, "Name and message are required!")

    return redirect('index')












