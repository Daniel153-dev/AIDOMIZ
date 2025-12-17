from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, PrestataireProfile, DocumentVerification, Availability, SpecialAvailability


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_active')
    list_filter = ('user_type', 'is_active', 'is_email_verified', 'is_phone_verified')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('user_type', 'phone_number', 'is_phone_verified', 'is_email_verified',
                      'profile_picture', 'date_of_birth', 'preferred_language')
        }),
        ('Adresse', {
            'fields': ('address_line1', 'address_line2', 'city', 'postal_code', 'country',
                      'latitude', 'longitude')
        }),
    )


@admin.register(PrestataireProfile)
class PrestataireProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'business_name', 'verification_status', 'rating', 'is_available')
    list_filter = ('verification_status', 'is_available', 'auto_accept_bookings')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'business_name')
    readonly_fields = ('rating', 'total_reviews', 'total_bookings', 'acceptance_rate')


@admin.register(DocumentVerification)
class DocumentVerificationAdmin(admin.ModelAdmin):
    list_display = ('prestataire', 'document_type', 'is_verified', 'uploaded_at')
    list_filter = ('document_type', 'is_verified')
    search_fields = ('prestataire__user__username', 'prestataire__business_name')


@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ('prestataire', 'day_of_week', 'start_time', 'end_time', 'is_available')
    list_filter = ('day_of_week', 'is_available')


@admin.register(SpecialAvailability)
class SpecialAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('prestataire', 'date', 'start_time', 'end_time', 'is_available')
    list_filter = ('is_available', 'date')
    search_fields = ('prestataire__user__username',)