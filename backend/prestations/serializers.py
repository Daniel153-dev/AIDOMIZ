from rest_framework import serializers
from .models import ServiceCategory, Service, PrestataireService, ServiceOption


class ServiceCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceCategory
        fields = '__all__'


class ServiceOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceOption
        fields = '__all__'


class ServiceSerializer(serializers.ModelSerializer):
    category = ServiceCategorySerializer(read_only=True)
    options = ServiceOptionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Service
        fields = '__all__'


class PrestataireServiceSerializer(serializers.ModelSerializer):
    service = ServiceSerializer(read_only=True)
    prestataire_name = serializers.CharField(source='prestataire.user.get_full_name', read_only=True)
    prestataire_rating = serializers.DecimalField(source='prestataire.rating', max_digits=3, decimal_places=2, read_only=True)
    
    class Meta:
        model = PrestataireService
        fields = '__all__'