from django.contrib import admin

from .models import Subscription, UsageLog, UserBudget


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        'service_name',
        'user',
        'category',
        'monthly_cost',
        'previous_monthly_cost',
        'renewal_date',
        'auto_renew',
        'is_active',
    )
    list_filter = ('category', 'billing_cycle', 'auto_renew', 'is_active')
    search_fields = ('service_name', 'plan_name', 'payment_method', 'user__username')
    date_hierarchy = 'renewal_date'


@admin.register(UsageLog)
class UsageLogAdmin(admin.ModelAdmin):
    list_display = ('subscription', 'used_on', 'minutes_used', 'note')
    search_fields = ('subscription__service_name', 'note')


@admin.register(UserBudget)
class UserBudgetAdmin(admin.ModelAdmin):
    list_display = ('user', 'monthly_budget', 'updated_at')
    search_fields = ('user__username', 'user__email')
