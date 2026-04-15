from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from subscriptions.models import Subscription, UserBudget


class Command(BaseCommand):
    help = 'Create a demo user and realistic subscription records.'

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(
            username='demo',
            defaults={'email': 'demo@example.com'},
        )
        if created:
            user.set_password('DemoPass123')
            user.save()

        today = timezone.localdate()
        UserBudget.objects.update_or_create(user=user, defaults={'monthly_budget': Decimal('6500.00')})

        rows = [
            ('Netflix', 'entertainment', 'Premium 4K', '649.00', '499.00', 3, today - timedelta(days=9), 18),
            ('Spotify', 'music', 'Individual', '119.00', '99.00', 12, today - timedelta(days=2), 34),
            ('Notion', 'productivity', 'Plus', '830.00', None, 25, today - timedelta(days=58), 3),
            ('Google One', 'cloud', '200 GB', '210.00', None, 6, today - timedelta(days=90), 0),
            ('Coursera', 'education', 'Plus', '4999.00', '3999.00', 35, today - timedelta(days=70), 1),
            ('Cult Fit', 'fitness', 'Elite', '1499.00', None, 2, today - timedelta(days=80), 0),
            ('TradingView', 'finance', 'Essential', '1199.00', '999.00', 18, today - timedelta(days=12), 9),
        ]

        for service_name, category, plan, cost, previous_cost, renewal_offset, last_used, usage in rows:
            Subscription.objects.update_or_create(
                user=user,
                service_name=service_name,
                defaults={
                    'category': category,
                    'plan_name': plan,
                    'monthly_cost': Decimal(cost),
                    'previous_monthly_cost': Decimal(previous_cost) if previous_cost else None,
                    'price_changed_on': today - timedelta(days=20) if previous_cost else None,
                    'billing_cycle': 'monthly',
                    'renewal_date': today + timedelta(days=renewal_offset),
                    'payment_method': 'UPI / Card',
                    'auto_renew': True,
                    'last_used_at': last_used,
                    'usage_count': usage,
                    'is_active': True,
                },
            )

        self.stdout.write(self.style.SUCCESS('Demo account ready: demo / DemoPass123'))
