

from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    REQUIRED_FIELDS = ['email', 'role']

    ROLE_CHOICES = [
        ('CLIENT', 'Client'),
        ('LAWYER', 'Lawyer'),
        ('INSTITUTION', 'Institution'),
        ('ADMIN', 'Admin'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} - {self.role}"


class LawyerProfile(models.Model):

    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Prefer not to say'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='lawyer_profile'
    )

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        blank=True,
        default=''
    )

    profile_picture = models.ImageField(
        upload_to='lawyer_profiles/',
        blank=True,
        null=True
    )

    bar_council_number = models.CharField(max_length=100)
    state_bar_council = models.CharField(max_length=100)
    qualifications = models.TextField()
    experience = models.PositiveIntegerField()
    specialization = models.CharField(max_length=100)
    location = models.CharField(max_length=150)
    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    languages = models.CharField(max_length=200)

    verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
        ],
        default='PENDING'
    )

    def __str__(self):
        return self.user.username


class InstitutionProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='institution_profile'
    )

    institution_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=150)
    institution_type = models.CharField(max_length=100)

    def __str__(self):
        return self.institution_name


class ConsultationRequest(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='consultation_requests_sent'
    )

    lawyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='consultation_requests_received'
    )

    legal_concern = models.TextField()

    predicted_category = models.CharField(
        max_length=100,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Request from {self.client.username} to {self.lawyer.username}"


# ==========================================
# INSTITUTION HIRING REQUIREMENTS
# ==========================================

class HiringRequirement(models.Model):

    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('CLOSED', 'Closed'),
    ]

    institution = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='hiring_requirements'
    )

    title = models.CharField(max_length=200)
    legal_category = models.CharField(max_length=100)
    description = models.TextField()
    required_experience = models.PositiveIntegerField(default=0)
    experience_range = models.CharField(max_length=50, blank=True)
    location = models.CharField(max_length=200, blank=True)
    budget = models.CharField(max_length=100, blank=True)
    hiring_type = models.CharField(max_length=50, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='OPEN'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.institution.username}"


# ==========================================
# LAWYER APPLICATIONS
# ==========================================

class LawyerApplication(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    requirement = models.ForeignKey(
        HiringRequirement,
        on_delete=models.CASCADE,
        related_name='applications'
    )

    lawyer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='hiring_applications'
    )

    cover_message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('requirement', 'lawyer')

    def __str__(self):
        return f"{self.lawyer.username} - {self.requirement.title}"
