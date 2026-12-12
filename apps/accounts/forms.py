from django import forms
from django.contrib.auth import authenticate, get_user_model

User = get_user_model()


class StudentRegistrationForm(forms.Form):
    full_name = forms.CharField(
        max_length=150,
        label="Full Name",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. Deep Patel',
            'autocomplete': 'name',
        })
    )
    username = forms.CharField(
        max_length=150,
        label="Username / Mobile Number",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or 10-digit Mobile',
            'autocomplete': 'username',
        })
    )
    email = forms.EmailField(
        required=True,
        label="Email Address",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'name@example.com',
            'autocomplete': 'email',
        })
    )
    password1 = forms.CharField(
        min_length=4,
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Minimum 4 characters',
            'autocomplete': 'new-password',
        })
    )
    password2 = forms.CharField(
        min_length=4,
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter password',
            'autocomplete': 'new-password',
        })
    )

    def clean_username(self):
        username = self.cleaned_data['username'].strip()
        if ' ' in username:
            raise forms.ValidationError("Username cannot contain spaces.")
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username or mobile number is already registered. Please login.")
        return username

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if not email:
            raise forms.ValidationError("Email address is required.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered. Please login or use another email.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', "Passwords do not match.")
        return cleaned

    def save(self):
        full_name = self.cleaned_data['full_name'].strip()
        parts = full_name.split(' ', 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ''

        user = User(
            username=self.cleaned_data['username'],
            first_name=first_name,
            last_name=last_name,
            email=self.cleaned_data['email'],
        )
        user.set_password(self.cleaned_data['password1'])
        user.save()
        return user


class StudentLoginForm(forms.Form):
    username = forms.CharField(
        label="Username / Mobile / Email",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username, Mobile or Email',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
        })
    )

    def clean(self):
        cleaned = super().clean()
        identifier = (cleaned.get('username') or '').strip()
        password = cleaned.get('password')

        if identifier and password:
            user_obj = User.objects.filter(username__iexact=identifier).first()
            if not user_obj and '@' in identifier:
                user_obj = User.objects.filter(email__iexact=identifier).first()

            actual_username = user_obj.username if user_obj else identifier
            user = authenticate(username=actual_username, password=password)
            if user is None:
                raise forms.ValidationError("Invalid username/email or password.")
            if not user.is_active:
                raise forms.ValidationError("This account is inactive.")
            cleaned['user'] = user
        return cleaned


class ProfileUpdateForm(forms.Form):
    first_name = forms.CharField(
        max_length=150,
        label="First Name",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=150,
        required=False,
        label="Last Name",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    email = forms.EmailField(
        required=True,
        label="Email Address",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'})
    )

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = (self.cleaned_data.get('email') or '').strip().lower()
        if not email:
            raise forms.ValidationError("Email address is required.")
        qs = User.objects.filter(email__iexact=email)
        if self.user:
            qs = qs.exclude(pk=self.user.pk)
        if qs.exists():
            raise forms.ValidationError("This email is already used by another account.")
        return email
