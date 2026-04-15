from collections import defaultdict
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone


def cancellation_score(subscription):
    score = 0
    reasons = []

    if subscription.monthly_cost >= Decimal('1000'):
        score += 22
        reasons.append('high monthly cost')
    elif subscription.monthly_cost >= Decimal('500'):
        score += 12
        reasons.append('moderate monthly cost')

    if subscription.usage_count == 0:
        score += 30
        reasons.append('no recorded usage')
    elif subscription.usage_count <= 2:
        score += 16
        reasons.append('low recorded usage')

    if subscription.last_used_at is None:
        score += 20
        reasons.append('last-used date missing')
    elif subscription.unused_days >= 60:
        score += 28
        reasons.append(f'not used for {subscription.unused_days} days')
    elif subscription.unused_days >= 30:
        score += 14
        reasons.append(f'not used for {subscription.unused_days} days')

    if subscription.is_due_soon and subscription.auto_renew:
        score += 14
        reasons.append('auto-renewal is due soon')

    if subscription.has_price_increase:
        score += 10
        reasons.append('price recently increased')

    score = min(score, 100)
    if score >= 70:
        label = 'Cancel Candidate'
    elif score >= 40:
        label = 'Review'
    else:
        label = 'Keep'

    return {
        'score': score,
        'label': label,
        'reasons': reasons or ['healthy usage and cost pattern'],
    }


def price_increase_payload(subscription):
    amount = subscription.price_increase_amount
    percent = subscription.price_increase_percent
    return {
        'previous_monthly_cost': float(subscription.previous_monthly_cost) if subscription.previous_monthly_cost else None,
        'price_changed_on': subscription.price_changed_on.isoformat() if subscription.price_changed_on else None,
        'increase_amount': float(amount) if amount is not None else None,
        'increase_percent': round(float(percent), 2) if percent is not None else None,
        'has_price_increase': subscription.has_price_increase,
    }


def budget_health(total_monthly, monthly_budget):
    remaining = monthly_budget - total_monthly
    percentage_used = Decimal('0.00')
    if monthly_budget > 0:
        percentage_used = (total_monthly / monthly_budget) * Decimal('100')
    status = 'On Track'
    if monthly_budget == 0:
        status = 'No Budget Set'
    elif remaining < 0:
        status = 'Over Budget'
    elif percentage_used >= 85:
        status = 'Near Limit'
    return {
        'monthly_budget': monthly_budget,
        'remaining': remaining,
        'percentage_used': min(percentage_used, Decimal('999.99')),
        'progress_percent': min(percentage_used, Decimal('100.00')),
        'status': status,
    }


def subscription_analysis(queryset):
    today = timezone.localdate()
    active = queryset.filter(is_active=True)
    total_monthly = active.aggregate(total=Sum('monthly_cost'))['total'] or Decimal('0.00')
    annual_projection = total_monthly * Decimal('12')

    due_soon = []
    unused = []
    category_totals = defaultdict(lambda: Decimal('0.00'))
    upcoming = []

    for subscription in active:
        category_totals[subscription.get_category_display()] += subscription.monthly_cost
        days = (subscription.renewal_date - today).days
        if 0 <= days <= 7:
            due_soon.append(subscription)
        if subscription.is_unused:
            unused.append(subscription)
        if days >= 0:
            upcoming.append(subscription)

    potential_savings = sum((item.monthly_cost for item in unused), Decimal('0.00'))
    risk_score = min(100, len(due_soon) * 12 + len(unused) * 18 + int(total_monthly // 100))
    scored_subscriptions = [
        {'subscription': item, **cancellation_score(item)}
        for item in active
    ]
    scored_subscriptions.sort(key=lambda item: item['score'], reverse=True)
    price_increases = [item for item in active if item.has_price_increase]

    insights = []
    if due_soon:
        insights.append(f'{len(due_soon)} renewal alert needs attention in the next 7 days.')
    if unused:
        insights.append(f'{len(unused)} subscription may be unused and can save Rs. {potential_savings}/month.')
    if total_monthly:
        insights.append(f'Current monthly commitment is Rs. {total_monthly}, projected at Rs. {annual_projection}/year.')
    if price_increases:
        insights.append(f'{len(price_increases)} subscription has a recorded price increase.')
    if not insights:
        insights.append('Your subscription stack is clean right now.')

    return {
        'total_monthly': total_monthly,
        'annual_projection': annual_projection,
        'active_count': active.count(),
        'due_soon_count': len(due_soon),
        'unused_count': len(unused),
        'potential_savings': potential_savings,
        'risk_score': risk_score,
        'due_soon': due_soon,
        'unused': unused,
        'upcoming': sorted(upcoming, key=lambda item: item.renewal_date)[:5],
        'category_breakdown': dict(sorted(category_totals.items())),
        'cancellation_scores': scored_subscriptions[:5],
        'price_increases': price_increases,
        'insights': insights,
    }


def to_api_payload(queryset):
    analysis = subscription_analysis(queryset)
    return {
        'summary': {
            'total_monthly': float(analysis['total_monthly']),
            'annual_projection': float(analysis['annual_projection']),
            'active_count': analysis['active_count'],
            'due_soon_count': analysis['due_soon_count'],
            'unused_count': analysis['unused_count'],
            'potential_savings': float(analysis['potential_savings']),
            'risk_score': analysis['risk_score'],
        },
        'category_breakdown': [
            {'category': category, 'amount': float(amount)}
            for category, amount in analysis['category_breakdown'].items()
        ],
        'renewal_alerts': [
            {
                'id': item.id,
                'service_name': item.service_name,
                'renewal_date': item.renewal_date.isoformat(),
                'days_until_renewal': item.days_until_renewal,
                'monthly_cost': float(item.monthly_cost),
            }
            for item in analysis['due_soon']
        ],
        'unused_subscriptions': [
            {
                'id': item.id,
                'service_name': item.service_name,
                'last_used_at': item.last_used_at.isoformat() if item.last_used_at else None,
                'usage_count': item.usage_count,
                'monthly_cost': float(item.monthly_cost),
            }
            for item in analysis['unused']
        ],
        'cancellation_scores': [
            {
                'id': item['subscription'].id,
                'service_name': item['subscription'].service_name,
                'monthly_cost': float(item['subscription'].monthly_cost),
                'score': item['score'],
                'label': item['label'],
                'reasons': item['reasons'],
            }
            for item in analysis['cancellation_scores']
        ],
        'price_increases': [
            {
                'id': item.id,
                'service_name': item.service_name,
                'monthly_cost': float(item.monthly_cost),
                **price_increase_payload(item),
            }
            for item in analysis['price_increases']
        ],
        'insights': analysis['insights'],
    }


def savings_simulation(queryset, selected_ids):
    active = queryset.filter(is_active=True)
    selected = active.filter(id__in=selected_ids)
    monthly_savings = selected.aggregate(total=Sum('monthly_cost'))['total'] or Decimal('0.00')
    current_monthly = active.aggregate(total=Sum('monthly_cost'))['total'] or Decimal('0.00')
    return {
        'selected_count': selected.count(),
        'monthly_savings': monthly_savings,
        'annual_savings': monthly_savings * Decimal('12'),
        'current_monthly': current_monthly,
        'new_monthly_total': max(current_monthly - monthly_savings, Decimal('0.00')),
        'selected': selected,
    }
