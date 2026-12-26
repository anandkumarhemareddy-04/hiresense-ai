from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(role):

    def decorator(view_func):

        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):

            if request.user.role != role:
                raise PermissionDenied(
                    "You are not authorized to access this page."
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
