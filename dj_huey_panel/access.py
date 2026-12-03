from .conf import get_config


def has_panel_access(user):
    if not (user.is_active and user.is_staff):
        return False
    permission = get_config("VIEW_PERMISSION")
    return permission is None or user.has_perm(permission)
