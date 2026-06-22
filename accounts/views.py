from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_login_out
from django.shortcuts import redirect, render

from accounts.forms import RoleAuthenticationForm


def role_select(request):
    """Landing page where the user picks which role they are logging in as."""
    if request.user.is_authenticated:
        return _redirect_for_user(request.user)
    return render(request, 'accounts/role_select.html')


def _redirect_for_user(user):
    if user.is_superuser:
        return redirect('admin_panel:dashboard')
    if hasattr(user, 'commissioner_profile'):
        return redirect('commissioner:panel')
    if hasattr(user, 'booth'):
        return redirect('booth:entry')
    return redirect('accounts:role_select')


def _role_login(request, template_name, is_allowed, not_allowed_message, success_redirect_name):
    if request.user.is_authenticated and is_allowed(request.user):
        return redirect(success_redirect_name)

    error = None
    if request.method == 'POST':
        form = RoleAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if is_allowed(user):
                auth_login(request, user)
                return redirect(success_redirect_name)
            error = not_allowed_message
        else:
            error = "Invalid username or password."
    else:
        form = RoleAuthenticationForm()

    return render(request, template_name, {'form': form, 'error': error})


def admin_login(request):
    return _role_login(
        request,
        'accounts/admin_login.html',
        is_allowed=lambda u: u.is_superuser,
        not_allowed_message="This account is not registered as a Main Administrator.",
        success_redirect_name='admin_panel:dashboard',
    )


def commissioner_login(request):
    return _role_login(
        request,
        'accounts/commissioner_login.html',
        is_allowed=lambda u: hasattr(u, 'commissioner_profile') and u.commissioner_profile.is_active,
        not_allowed_message="This account is not registered as an Election Commissioner.",
        success_redirect_name='commissioner:panel',
    )


def booth_login(request):
    return _role_login(
        request,
        'accounts/booth_login.html',
        is_allowed=lambda u: hasattr(u, 'booth') and u.booth.is_active,
        not_allowed_message="This account is not registered as a Voting Booth.",
        success_redirect_name='booth:entry',
    )


def logout_view(request):
    auth_login_out(request)
    return redirect('accounts:role_select')
