from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Subscription, UserBudget


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class SubscriptionForm(forms.ModelForm):
    class Meta:
        model = Subscription
        fields = [
            'service_name',
            'category',
            'plan_name',
            'monthly_cost',
            'previous_monthly_cost',
            'price_changed_on',
            'billing_cycle',
            'renewal_date',
            'payment_method',
            'auto_renew',
            'last_used_at',
            'usage_count',
            'notes',
            'is_active',
        ]
        widgets = {
            'renewal_date': forms.DateInput(attrs={'type': 'date'}),
            'price_changed_on': forms.DateInput(attrs={'type': 'date'}),
            'last_used_at': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name in ['auto_renew', 'is_active']:
                field.widget.attrs.update({'class': 'form-check-input'})
            elif name == 'notes':
                field.widget.attrs.update({'class': 'form-control'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

    def clean_monthly_cost(self):
        value = self.cleaned_data['monthly_cost']
        if value < 0:
            raise forms.ValidationError('Monthly cost cannot be negative.')
        return value

    def clean_previous_monthly_cost(self):
        value = self.cleaned_data.get('previous_monthly_cost')
        if value is not None and value < 0:
            raise forms.ValidationError('Previous monthly cost cannot be negative.')
        return value


class BudgetForm(forms.ModelForm):
    class Meta:
        model = UserBudget
        fields = ['monthly_budget']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['monthly_budget'].widget.attrs.update({'class': 'form-control'})

    def clean_monthly_budget(self):
        value = self.cleaned_data['monthly_budget']
        if value < 0:
            raise forms.ValidationError('Budget cannot be negative.')
        return value
