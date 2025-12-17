"""
Commande Django pour nettoyer les produits expirés.
Utilisation: python manage.py cleanup_expired_products
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from comptes.models import Produit


class Command(BaseCommand):
    help = 'Supprime les produits dont la date d\'expiration est dépassée'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Afficher les produits à supprimer sans les supprimer réellement',
        )

    def handle(self, *args, **options):
        now = timezone.now()
        
        # Récupérer les produits expirés
        expired_products = Produit.objects.filter(
            expires_at__isnull=False,
            expires_at__lte=now
        )
        
        count = expired_products.count()
        
        if count == 0:
            self.stdout.write(
                self.style.SUCCESS('Aucun produit expiré trouvé.')
            )
            return
        
        if options['dry_run']:
            self.stdout.write(
                self.style.WARNING(f'Mode dry-run: {count} produit(s) seraient supprimés:')
            )
            for product in expired_products:
                self.stdout.write(
                    f'  - ID: {product.id}, Nom: {product.nom}, '
                    f'Expiré le: {product.expires_at.strftime("%Y-%m-%d %H:%M")}'
                )
        else:
            # Supprimer les produits expirés
            deleted_count, _ = expired_products.delete()
            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ {deleted_count} produit(s) expiré(s) supprimé(s) avec succès.'
                )
            )
