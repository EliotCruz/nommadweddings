from allauth.account.decorators import secure_admin_login
from django.conf import settings
from django.contrib import admin
from django.contrib.auth import admin as auth_admin
from django.utils.translation import gettext_lazy as _

from allauth.account.models import EmailAddress
from allauth.account.admin import EmailAddressAdmin as AllauthEmailAddressAdmin


from .forms import UserAdminChangeForm
from .forms import UserAdminCreationForm
from .models import User

from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

if settings.DJANGO_ADMIN_FORCE_ALLAUTH:
    # Force the `admin` sign in process to go through the `django-allauth` workflow:
    # https://docs.allauth.org/en/latest/common/admin.html#admin
    admin.autodiscover()
    admin.site.login = secure_admin_login(admin.site.login)  # type: ignore[method-assign]

# 1. Primero intentamos desenmascarar el registro original de Allauth
try:
    admin.site.unregister(EmailAddress)
except admin.sites.NotRegistered:
    pass


# 2. Creamos la nueva clase heredando de Unfold
@admin.register(EmailAddress)
class EmailAddressAdmin(AllauthEmailAddressAdmin, ModelAdmin):
    # Heredamos AllauthEmailAddressAdmin para mantener la lógica de validación
    # y ModelAdmin para aplicar los estilos de Unfold.

    # Opcional: Puedes añadir Tabs o customizar campos aquí
    list_display = ("email", "user", "verified", "primary")
    search_fields = ("email", "user__email", "user__first_name")

@admin.register(User)
#class UserAdmin(auth_admin.UserAdmin):
class UserAdmin(ModelAdmin, auth_admin.UserAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    readonly_fields = ("uuid",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal info"), {"fields": ("first_name", "last_name")}),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
    list_display = [
        "email",
        "first_name",
        "last_name",
        "is_active",
        "is_staff",
        "is_superuser",
    ]
    search_fields = ["email", "first_name", "last_name"]
    ordering = ("email", "first_name", "last_name")
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "first_name",
                    "last_name",
                    "password1",
                    "password2",
                ),
            },
        ),
    )
