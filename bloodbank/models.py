from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from datetime import timedelta

class Donor(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    blood_group = models.CharField(max_length=5)
    location = models.CharField(max_length=100)
    last_donation_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')  

    # Eligibility fields
    age = models.PositiveIntegerField(null=True, blank=True)
    weight = models.PositiveIntegerField(null=True, blank=True)
    illness = models.CharField(max_length=3, null=True, blank=True)
    recent_surgery_tattoo = models.CharField(max_length=3, null=True,blank=True)
    # Add these inside the model
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)
  

    def __str__(self):
        return self.user.username

    @property
    def next_eligible_date(self):
        """Returns the date when the donor can next donate blood (120 days after last donation)."""
        if self.last_donation_date:
            return self.last_donation_date + timedelta(days=120)
        return None





class BloodRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
   
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    blood_group = models.CharField(max_length=3)
    city = models.CharField(max_length=100)
    hospital = models.CharField(max_length=200)
    required_date = models.DateField()
    reason = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    


    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.blood_group}"



class Feedback(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100, blank=True, null=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.location}"


class Donation(models.Model):
    donor = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    blood_group = models.CharField(max_length=3)
    location = models.CharField(max_length=100)
    receiver = models.CharField(max_length=100)  # hospital/patient name

    def _str_(self):
        return f"{self.donor.username} - {self.date}"