from django.contrib import admin
from .models import ProviderGallery


@admin.register(ProviderGallery)
class ProviderGalleryAdmin(admin.ModelAdmin):
    list_display = ['id', 'provider', 'order', 'uploaded_at']
    list_filter = ['uploaded_at', 'provider']
    search_fields = ['provider__email', 'provider__prenom', 'provider__nom']
    ordering = ['provider', 'order']
    readonly_fields = ['uploaded_at', 'updated_at']
    
    fieldsets = (
        ('Informations', {
            'fields': ('provider', 'image', 'order')
        }),
        ('Dates', {
            'fields': ('uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('provider')
