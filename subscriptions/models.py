from django.conf import settings
from django.db import models
from django.utils import timezone


class Subscription(models.Model):
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
    ]

    CATEGORIES = [
        ('entertainment', 'Entertainment'),
        ('music', 'Music'),
        ('productivity', 'Productivity'),
        ('cloud', 'Cloud Storage'),
        ('fitness', 'Fitness'),
        ('education', 'Education'),
        ('finance', 'Finance'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    service_name = models.CharField(max_length=120)
    category = models.CharField(max_length=40, choices=CATEGORIES, default='other')
    plan_name = models.CharField(max_length=120, blank=True)
    monthly_cost = models.DecimalField(max_digits=10, decimal_places=2)
    previous_monthly_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_changed_on = models.DateField(null=True, blank=True)
    billing_cycle = models.CharField(max_length=20, choices=BILLING_CYCLES, default='monthly')
    renewal_date = models.DateField()
    payment_method = models.CharField(max_length=80, blank=True)
    auto_renew = models.BooleanField(default=True)
    last_used_at = models.DateField(null=True, blank=True)
    usage_count = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['renewal_date', 'service_name']
        indexes = [
            models.Index(fields=['user', 'renewal_date']),
            models.Index(fields=['user', 'category']),
            models.Index(fields=['user', 'is_active']),
        ]

    def __str__(self):
        return self.service_name

    @property
    def days_until_renewal(self):
        return (self.renewal_date - timezone.localdate()).days

    @property
    def is_due_soon(self):
        return self.is_active and 0 <= self.days_until_renewal <= 7

    @property
    def is_overdue(self):
        return self.is_active and self.days_until_renewal < 0

    @property
    def unused_days(self):
        if not self.last_used_at:
            return None
        return (timezone.localdate() - self.last_used_at).days

    @property
    def is_unused(self):
        return self.is_active and (
            self.usage_count == 0 or self.last_used_at is None or self.unused_days >= 45
        )

    @property
    def price_increase_amount(self):
        if not self.previous_monthly_cost:
            return None
        return self.monthly_cost - self.previous_monthly_cost

    @property
    def price_increase_percent(self):
        if not self.previous_monthly_cost or self.previous_monthly_cost == 0:
            return None
        return (self.price_increase_amount / self.previous_monthly_cost) * 100

    @property
    def has_price_increase(self):
        return self.price_increase_amount is not None and self.price_increase_amount > 0


class UserBudget(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscription_budget')
    monthly_budget = models.DecimalField(max_digits=10, decimal_places=2, default=2500)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.user} budget: {self.monthly_budget}'


class UsageLog(models.Model):
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE, related_name='usage_logs')
    used_on = models.DateField(default=timezone.localdate)
    minutes_used = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=180, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-used_on', '-created_at']

    def __str__(self):
        return f'{self.subscription.service_name} on {self.used_on}'
