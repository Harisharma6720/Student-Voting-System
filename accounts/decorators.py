from functools import wraps

from django.contrib.auth.views import redirect_to_login


def admin_required(view_func):
    """Allow only the Main Administrator (Django superuser)."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        return redirect_to_login(request.get_full_path(), login_url='accounts:admin_login')
    return wrapper


def commissioner_required(view_func):
    """Allow only the Election Commissioner account."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and hasattr(request.user, 'commissioner_profile'):
            return view_func(request, *args, **kwargs)
        return redirect_to_login(request.get_full_path(), login_url='accounts:commissioner_login')
    return wrapper


def booth_required(view_func):
    """Allow only a Booth login account."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and hasattr(request.user, 'booth'):
            return view_func(request, *args, **kwargs)
        return redirect_to_login(request.get_full_path(), login_url='accounts:booth_login')
    return wrapper
