import json

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .forms import BudgetForm, RegisterForm, SubscriptionForm
from .models import Subscription, UserBudget
from .services import budget_health, cancellation_score, price_increase_payload, savings_simulation, subscription_analysis, to_api_payload


class UserLoginView(LoginView):
    authentication_form = AuthenticationForm
    template_name = 'subscriptions/login.html'
    redirect_authenticated_user = True


class UserLogoutView(LogoutView):
    next_page = reverse_lazy('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data['email']
        user.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'subscriptions/register.html', {'form': form})


@login_required
def dashboard(request):
    subscriptions = Subscription.objects.filter(user=request.user)
    analysis = subscription_analysis(subscriptions)
    budget, _ = UserBudget.objects.get_or_create(user=request.user)
    budget_status = budget_health(analysis['total_monthly'], budget.monthly_budget)
    form = SubscriptionForm()
    return render(
        request,
        'subscriptions/dashboard.html',
        {
            'analysis': analysis,
            'budget': budget,
            'budget_status': budget_status,
            'budget_form': BudgetForm(instance=budget),
            'form': form,
            'subscriptions': subscriptions.filter(is_active=True)[:6],
        },
    )


@login_required
def subscriptions_page(request):
    form = SubscriptionForm()
    return render(request, 'subscriptions/subscriptions.html', {'form': form})


def _subscription_dict(subscription):
    return {
        'id': subscription.id,
        'service_name': subscription.service_name,
        'category': subscription.get_category_display(),
        'category_value': subscription.category,
        'plan_name': subscription.plan_name,
        'monthly_cost': float(subscription.monthly_cost),
        'previous_monthly_cost': float(subscription.previous_monthly_cost) if subscription.previous_monthly_cost else '',
        'price_changed_on': subscription.price_changed_on.isoformat() if subscription.price_changed_on else '',
        'price': price_increase_payload(subscription),
        'billing_cycle': subscription.get_billing_cycle_display(),
        'billing_cycle_value': subscription.billing_cycle,
        'renewal_date': subscription.renewal_date.isoformat(),
        'payment_method': subscription.payment_method,
        'auto_renew': subscription.auto_renew,
        'last_used_at': subscription.last_used_at.isoformat() if subscription.last_used_at else '',
        'usage_count': subscription.usage_count,
        'notes': subscription.notes,
        'is_active': subscription.is_active,
        'days_until_renewal': subscription.days_until_renewal,
        'is_due_soon': subscription.is_due_soon,
        'is_unused': subscription.is_unused,
        'cancellation': cancellation_score(subscription),
    }


def _json_body(request):
    try:
        return json.loads(request.body.decode('utf-8') or '{}')
    except json.JSONDecodeError:
        return None


@login_required
@require_http_methods(['GET', 'POST'])
def api_subscriptions(request):
    if request.method == 'POST':
        form = SubscriptionForm(request.POST)
        if form.is_valid():
            subscription = form.save(commit=False)
            subscription.user = request.user
            subscription.save()
            return JsonResponse({'ok': True, 'subscription': _subscription_dict(subscription)}, status=201)
        return JsonResponse({'ok': False, 'errors': form.errors}, status=400)

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', 'active')
    category = request.GET.get('category', '').strip()
    queryset = Subscription.objects.filter(user=request.user)
    if status == 'active':
        queryset = queryset.filter(is_active=True)
    elif status == 'inactive':
        queryset = queryset.filter(is_active=False)
    if category:
        queryset = queryset.filter(category=category)
    if search:
        queryset = queryset.filter(service_name__icontains=search)

    paginator = Paginator(queryset, 8)
    page = paginator.get_page(request.GET.get('page', 1))
    return JsonResponse(
        {
            'ok': True,
            'subscriptions': [_subscription_dict(item) for item in page.object_list],
            'page': page.number,
            'num_pages': paginator.num_pages,
            'total': paginator.count,
        }
    )


@login_required
@require_http_methods(['GET', 'PUT', 'DELETE'])
def api_subscription_detail(request, pk):
    subscription = get_object_or_404(Subscription, pk=pk, user=request.user)
    if request.method == 'GET':
        return JsonResponse({'ok': True, 'subscription': _subscription_dict(subscription)})

    if request.method == 'DELETE':
        subscription.delete()
        return JsonResponse({'ok': True})

    payload = _json_body(request)
    if payload is None:
        return HttpResponseBadRequest('Invalid JSON')
    old_monthly_cost = subscription.monthly_cost
    form = SubscriptionForm(payload, instance=subscription)
    if form.is_valid():
        updated = form.save(commit=False)
        if (
            updated.monthly_cost != old_monthly_cost
            and not updated.previous_monthly_cost
        ):
            updated.previous_monthly_cost = old_monthly_cost
            updated.price_changed_on = timezone.localdate()
        updated.save()
        return JsonResponse({'ok': True, 'subscription': _subscription_dict(updated)})
    return JsonResponse({'ok': False, 'errors': form.errors}, status=400)


@login_required
def subscription_analysis_api(request):
    queryset = Subscription.objects.filter(user=request.user)
    payload = to_api_payload(queryset)
    budget, _ = UserBudget.objects.get_or_create(user=request.user)
    analysis = subscription_analysis(queryset)
    status = budget_health(analysis['total_monthly'], budget.monthly_budget)
    payload['budget_health'] = {
        'monthly_budget': float(status['monthly_budget']),
        'remaining': float(status['remaining']),
        'percentage_used': float(status['percentage_used']),
        'progress_percent': float(status['progress_percent']),
        'status': status['status'],
    }
    return JsonResponse(payload)


@login_required
@require_POST
def api_mark_used(request, pk):
    subscription = get_object_or_404(Subscription, pk=pk, user=request.user)
    subscription.usage_count += 1
    from django.utils import timezone

    subscription.last_used_at = timezone.localdate()
    subscription.save(update_fields=['usage_count', 'last_used_at', 'updated_at'])
    return JsonResponse({'ok': True, 'subscription': _subscription_dict(subscription)})


@login_required
@require_http_methods(['GET', 'POST'])
def api_budget_health(request):
    budget, _ = UserBudget.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = BudgetForm(request.POST, instance=budget)
        if form.is_valid():
            budget = form.save()
        else:
            return JsonResponse({'ok': False, 'errors': form.errors}, status=400)

    analysis = subscription_analysis(Subscription.objects.filter(user=request.user))
    status = budget_health(analysis['total_monthly'], budget.monthly_budget)
    return JsonResponse(
        {
            'ok': True,
            'monthly_budget': float(status['monthly_budget']),
            'remaining': float(status['remaining']),
            'percentage_used': float(status['percentage_used']),
            'progress_percent': float(status['progress_percent']),
            'status': status['status'],
            'current_monthly': float(analysis['total_monthly']),
        }
    )


@login_required
def api_cancellation_score(request):
    subscriptions = Subscription.objects.filter(user=request.user, is_active=True)
    return JsonResponse(
        {
            'ok': True,
            'scores': [
                {
                    'id': item.id,
                    'service_name': item.service_name,
                    'monthly_cost': float(item.monthly_cost),
                    **cancellation_score(item),
                }
                for item in subscriptions
            ],
        }
    )


@login_required
@require_POST
def api_savings_simulator(request):
    payload = _json_body(request)
    if payload is None:
        return HttpResponseBadRequest('Invalid JSON')
    selected_ids = payload.get('subscription_ids', [])
    simulation = savings_simulation(Subscription.objects.filter(user=request.user), selected_ids)
    return JsonResponse(
        {
            'ok': True,
            'selected_count': simulation['selected_count'],
            'monthly_savings': float(simulation['monthly_savings']),
            'annual_savings': float(simulation['annual_savings']),
            'current_monthly': float(simulation['current_monthly']),
            'new_monthly_total': float(simulation['new_monthly_total']),
            'selected': [
                {'id': item.id, 'service_name': item.service_name, 'monthly_cost': float(item.monthly_cost)}
                for item in simulation['selected']
            ],
        }
    )
