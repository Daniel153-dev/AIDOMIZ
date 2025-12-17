from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Booking, BookingMessage
from .serializers import BookingSerializer, BookingCreateSerializer, BookingMessageSerializer


class BookingListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'prestataire', 'service']

    def get_queryset(self):
        return Booking.objects.filter(client=self.request.user).select_related(
            'client', 'prestataire__user', 'service', 'service__category'
        ).order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BookingCreateSerializer
        return BookingSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking_data = serializer.save()

        # Si c'est déjà un dict (modifié dans create), le retourner directement
        if isinstance(booking_data, dict):
            return Response(booking_data, status=status.HTTP_201_CREATED)

        # Sinon, sérialiser normalement
        output_serializer = BookingSerializer(booking_data, context={'request': request})
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)


class BookingDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Booking.objects.filter(client=self.request.user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def accept_booking(request, booking_id):
    try:
        booking = Booking.objects.get(
            id=booking_id,
            prestataire__user=request.user,
            status='pending'
        )
        booking.status = 'accepted'
        booking.save()
        return Response({'status': 'accepted'})
    except Booking.DoesNotExist:
        return Response({'error': 'Réservation non trouvée'}, status=404)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def reject_booking(request, booking_id):
    try:
        booking = Booking.objects.get(
            id=booking_id,
            prestataire__user=request.user,
            status='pending'
        )
        booking.status = 'rejected'
        booking.save()
        return Response({'status': 'rejected'})
    except Booking.DoesNotExist:
        return Response({'error': 'Réservation non trouvée'}, status=404)


class BookingMessageListView(generics.ListCreateAPIView):
    serializer_class = BookingMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        booking_id = self.kwargs['booking_id']
        return BookingMessage.objects.filter(
            booking_id=booking_id,
            booking__client=self.request.user
        )
    
    def perform_create(self, serializer):
        serializer.save(
            sender=self.request.user,
            booking_id=self.kwargs['booking_id']
        )