from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.conf import settings
from django.contrib.auth import get_user_model
from apps.core.models import Role
from apps.teams.models import Team

User = get_user_model()

class LoginForm(AuthenticationForm):
    """
    Custom Login Form with optional Recaptcha placeholder.
    """
    def clean(self):
        cleaned_data = super().clean()
        # Placeholder for Recaptcha validation
        # recaptcha_response = self.context.get('request').POST.get('g-recaptcha-response')
        # if not self.verify_recaptcha(recaptcha_response):
        #     raise forms.ValidationError("Invalid CAPTCHA")
        return cleaned_data

    def verify_recaptcha(self, token):
        # TODO: Implement actual verification with settings.RECAPTCHA_SECRET_KEY
        return True

class CustomPasswordResetForm(PasswordResetForm):
    """
    Custom Password Reset form if needed later.
    """
    pass

class EmployeeCreationForm(forms.Form):
    email = forms.EmailField(label="Email Address")
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=30)
    employee_id = forms.CharField(required=False, label="Employee ID")
    phone_number = forms.CharField(required=False, label="Contact Number")
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)
    avatar = forms.ImageField(required=False, label="Profile Photo")
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ModelChoiceField(queryset=Role.objects.all(), required=False, label="Assign Role")
    reports_to = forms.ModelChoiceField(queryset=User.objects.all(), required=False, label="Reports To (Supervisor)")

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("User with this email already exists.")
        return email

class EmployeeUpdateForm(forms.Form):
    first_name = forms.CharField(max_length=30, required=False)
    last_name = forms.CharField(max_length=30, required=False)
    employee_id = forms.CharField(required=False, label="Employee ID")
    phone_number = forms.CharField(required=False, label="Contact Number")
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)
    avatar = forms.ImageField(required=False, label="Profile Photo")
    role = forms.ModelChoiceField(queryset=Role.objects.all(), required=False)
    is_active = forms.BooleanField(required=False, label="Active Account")
    reports_to = forms.ModelChoiceField(queryset=User.objects.all(), required=False, label="Reports To (Supervisor)")
