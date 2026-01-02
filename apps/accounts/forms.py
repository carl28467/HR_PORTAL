from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.conf import settings
from django.contrib.auth import get_user_model
from apps.core.models import Role
from apps.teams.models import Team
from django_recaptcha.fields import ReCaptchaField
from django_recaptcha.widgets import ReCaptchaV2Checkbox

User = get_user_model()

class LoginForm(AuthenticationForm):
    """
    Custom Login Form with optional Recaptcha placeholder.
    """
    captcha = ReCaptchaField(widget=ReCaptchaV2Checkbox)
    
    def clean(self):
        cleaned_data = super().clean()
        return cleaned_data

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
    role = forms.ModelChoiceField(queryset=Role.objects.exclude(name='Client'), required=False, label="Assign Role")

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
    role = forms.ModelChoiceField(queryset=Role.objects.exclude(name='Client'), required=False)
    is_active = forms.BooleanField(required=False, label="Active Account")
