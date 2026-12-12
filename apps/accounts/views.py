from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from apps.accounts.forms import ProfileUpdateForm, StudentLoginForm, StudentRegistrationForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.first_name or user.username}! Your account has been created.")
            next_url = request.GET.get('next') or request.POST.get('next')
            return redirect(next_url or 'accounts:dashboard')
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = StudentLoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            next_url = request.GET.get('next') or request.POST.get('next')
            return redirect(next_url or 'accounts:dashboard')
    else:
        form = StudentLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('home')


@login_required
def dashboard_view(request):
    attempts = []
    try:
        from apps.mocktests.models import TestAttempt
        attempts = TestAttempt.objects.filter(student=request.user).select_related('mock_test').order_by('-started_at')[:10]
    except Exception:
        pass
    return render(request, 'accounts/dashboard.html', {'attempts': attempts})


@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        action = request.POST.get('action', 'update_profile')

        if action == 'change_password':
            new_pw = (request.POST.get('new_password') or '').strip()
            confirm_pw = (request.POST.get('confirm_password') or '').strip()
            if len(new_pw) < 4:
                messages.error(request, "Password must be at least 4 characters long.")
            elif new_pw != confirm_pw:
                messages.error(request, "Passwords do not match.")
            else:
                user.set_password(new_pw)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password updated successfully.")
            return redirect('accounts:profile')

        form = ProfileUpdateForm(request.POST, user=user)
        if form.is_valid():
            user.first_name = form.cleaned_data['first_name'].strip()
            user.last_name = (form.cleaned_data.get('last_name') or '').strip()
            user.email = form.cleaned_data['email']
            user.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(
            initial={
                'first_name': user.first_name,
                'last_name': user.last_name,
                'email': user.email or '',
            },
            user=user,
        )

    return render(request, 'accounts/profile.html', {'form': form})
