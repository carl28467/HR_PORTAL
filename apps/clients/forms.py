from django import forms
from .models import Client, ClientMember
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'contact_email', 'contact_phone', 'notes', 'status']

class ClientMemberForm(forms.ModelForm):
    user = forms.ModelChoiceField(queryset=User.objects.filter(is_active=True))
    
    class Meta:
        model = ClientMember
    class Meta:
        model = ClientMember
        fields = ['user', 'role', 'can_chat']

class ClientRegistrationForm(forms.ModelForm):
    """
    Form for public client registration.
    """
    company_name = forms.CharField(max_length=255, label="Company Name")
    contact_name = forms.CharField(max_length=255, label="Contact Name")
    email = forms.EmailField(label="Email Address")
    phone = forms.CharField(max_length=50, label="Phone Number")
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False, label="Address")
    password = forms.CharField(widget=forms.PasswordInput, label="Password")
    password_confirm = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    class Meta:
        model = Client
        fields = ['company_name', 'contact_name', 'email', 'phone', 'address', 'password']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError("A user with this username already exists. Please login instead.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', "Passwords do not match")
        return cleaned_data

    @transaction.atomic
    def save(self, commit=True):
        email = self.cleaned_data['email']
        password = self.cleaned_data['password']
        contact_name = self.cleaned_data['contact_name']
        
        parts = contact_name.strip().split(' ', 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''
        
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone_number=self.cleaned_data.get('phone'),
            address=self.cleaned_data.get('address')
        )
        
        client = Client(
            name=self.cleaned_data['company_name'],
            contact_email=email,
            contact_phone=self.cleaned_data.get('phone', ''),
            status=Client.Status.ACTIVE 
        )
        if commit:
            client.save()
            ClientMember.objects.create(
                client=client,
                user=user,
                role=ClientMember.Role.VIEWER
            )
            from apps.core.models import Role
            client_role, _ = Role.objects.get_or_create(name="Client", defaults={'description': 'External Client User'})
            user.roles.add(client_role)
            
        return client

