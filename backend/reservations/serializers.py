from rest_framework import serializers
from .models import Booking, BookingOption, BookingStatusHistory, BookingMessage


class BookingSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    prestataire_name = serializers.CharField(source='prestataire.user.get_full_name', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)
    prestataire_info = serializers.SerializerMethodField()
    service_info = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = (
            'booking_reference', 'status', 'created_at', 'updated_at',
            'accepted_at', 'started_at', 'completed_at', 'cancelled_at'
        )

    def get_prestataire_info(self, obj):
        """Retourne les informations détaillées du prestataire"""
        user = obj.prestataire.user
        profile_picture_url = None
        if user.profile_picture:
            request = self.context.get('request')
            if request:
                profile_picture_url = request.build_absolute_uri(user.profile_picture.url)

        return {
            'id': obj.prestataire.id,
            'user_id': user.id,
            'business_name': obj.prestataire.business_name,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'profile_picture': profile_picture_url,
            'rating': float(obj.prestataire.rating),
            'phone': str(user.phone_number) if user.phone_number else None,
        }

    def get_service_info(self, obj):
        """Retourne les informations détaillées du service"""
        return {
            'id': obj.service.id,
            'name': obj.service.name,
            'description': obj.service.description,
            'category': obj.service.category.name if obj.service.category else None,
        }


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = (
            'prestataire', 'service', 'scheduled_date', 'scheduled_start_time',
            'scheduled_end_time', 'duration_hours', 'address_line1', 'address_line2',
            'city', 'postal_code', 'latitude', 'longitude', 'special_instructions',
            'service_price', 'options_price', 'travel_fee', 'is_recurring', 'recurrence_pattern'
        )

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        booking = super().create(validated_data)

        # Retourner le booking avec toutes les infos via BookingSerializer
        return BookingSerializer(booking, context=self.context).data


class BookingOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingOption
        fields = '__all__'


class BookingMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    
    class Meta:
        model = BookingMessage
        fields = '__all__'
        read_only_fields = ('sender', 'sent_at', 'read_at')