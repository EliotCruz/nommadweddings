from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import QuerySet
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import DetailView
from django.views.generic import RedirectView
from django.views.generic import UpdateView

from nommadweddings.users.models import User
from nommadweddings.weddings.models import Wedding


class UserDetailView(LoginRequiredMixin, DetailView):
    model = User
    slug_field = "uuid"
    slug_url_kwarg = "uuid"


user_detail_view = UserDetailView.as_view()


class UserUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = User
    fields = ["first_name", "last_name"]
    success_message = _("Information successfully updated")

    def get_success_url(self) -> str:
        assert self.request.user.is_authenticated  # type guard
        return self.request.user.get_absolute_url()

    def get_object(self, queryset: QuerySet | None = None) -> User:
        assert self.request.user.is_authenticated  # type guard
        return self.request.user


user_update_view = UserUpdateView.as_view()


class UserRedirectView(LoginRequiredMixin, RedirectView):
    permanent = False

    def get_redirect_url(self):
        """
        Punto de control post-login.
        Si falla aquí, verás el error 410 o 404 en /~redirect/
        """
        user = self.request.user

        # 1. Si es staff (tú o tu cliente), al Dashboard de Unfold
        if user.is_staff:
            return reverse("admin:index")

        # 2. Si es cliente (novios), a su estado de cuenta
        # ASEGÚRATE de que este nombre coincida con tu weddings/urls.py
        try:
            return reverse("weddings:status_client")
        except:
            # Fallback de seguridad por si la URL no está registrada
            return "/"

user_redirect_view = UserRedirectView.as_view()
