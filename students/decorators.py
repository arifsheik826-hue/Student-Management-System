from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def get_user_role(user):
    if user.is_superuser or user.groups.filter(name='Admin').exists():
        return 'Admin'
    if user.groups.filter(name='Faculty').exists():
        return 'Faculty'
    if user.groups.filter(name='Student').exists():
        return 'Student'
    return 'Admin'  # fallback for legacy local users without a group


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')

            role = get_user_role(request.user)
            if role in allowed_roles:
                return view_func(request, *args, **kwargs)

            messages.error(request, "You don't have permission to access that page.")
            if role == 'Student' and hasattr(request.user, 'student'):
                return redirect('student_detail', pk=request.user.student.pk)
            return redirect('dashboard')
        return _wrapped
    return decorator