
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, LawyerProfile, InstitutionProfile


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Legal Connect Information', {
            'fields': ('role', 'phone', 'is_verified')
        }),
    )

    list_display = ('username', 'email', 'role', 'is_verified', 'is_active')


@admin.register(LawyerProfile)
class LawyerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'experience', 'verification_status')
    list_filter = ('verification_status', 'specialization')


@admin.register(InstitutionProfile)
class InstitutionProfileAdmin(admin.ModelAdmin):
    list_display = ('institution_name', 'contact_person', 'institution_type')
