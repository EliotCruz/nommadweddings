import uuid as uuid_lib
from typing import ClassVar

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .managers import UserManager


class User(AbstractUser):
    """
    Default custom user model for Nommad Weddings.
    If adding fields that need to be filled at user signup,
    check forms.SignupForm and forms.SocialSignupForms accordingly.
    """

    class Tipo(models.TextChoices):
        INTERNO = "INT", "Interno"
        EXTERNO = "EXT", "Externo"

    uuid = models.UUIDField(
        unique=True,
        db_index=True,
        default=uuid_lib.uuid4,
        editable=False
    )
    first_name = models.CharField(_("first name"), max_length=150)
    last_name = models.CharField(_("last name"), max_length=150)
    email = models.EmailField(_("email address"), unique=True)
    username = None  # type: ignore[assignment]
    tipo = models.CharField(
        max_length=3,
        choices=Tipo.choices,
        default=Tipo.EXTERNO,
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = [
        "first_name",
        "last_name",
    ]

    objects: ClassVar[UserManager] = UserManager()


    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def is_interno(self):
        """Regresa True si el usuario es interno."""
        return self.tipo == self.Tipo.INTERNO

    @property
    def is_externo(self):
        """Regresa True si el usuario es ciudadano."""
        return self.tipo == self.Tipo.EXTERNO

    def has_group(self, groups):
        """Regresa True si el usuario pertenece a alguno de los grupos indicados."""
        if not isinstance(groups, list):
            groups = [groups]
        return self.groups.filter(name__in=groups).exists() or self.is_superuser

    def get_absolute_url(self) -> str:
        """Get URL for user's detail view.

        Returns:
            str: URL for user detail.

        """
        return reverse("User:detail", kwargs={"uuid": self.uuid})

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def save(self, *args, **kwargs):
        self.first_name = self.first_name.strip()
        self.last_name = self.last_name.strip()
        self.email = self.email.lower()
        super().save(*args, **kwargs)



class InternoManager(UserManager):
    def get_queryset(self):
        return super().get_queryset().filter(tipo=User.Tipo.INTERNO)

    def activos(self):
        """Return only active Internos."""
        return self.get_queryset().filter(is_active=True)


class Interno(User):
    objects = InternoManager()

    class Meta:
        proxy = True
        ordering = ("first_name", "last_name")

    def baja(self):
        """Mark the Interno as inactive."""
        self.user_permissions.clear()
        self.groups.clear()
        self.is_active = False
        self.save()

    def save(self, *args, **kwargs):
        if not self.pk:
            self.tipo = User.Tipo.INTERNO
        return super().save(*args, **kwargs)


class ExternoManager(UserManager):
    def get_queryset(self):
        return super().get_queryset().filter(tipo=User.Tipo.EXTERNO)


class Externo(User):
    objects = ExternoManager()

    class Meta:
        proxy = True
        ordering = ("first_name", "last_name")

    def baja(self):
        """Mark the Interno as inactive."""
        self.is_active = False
        self.save()

    def save(self, *args, **kwargs):
        if not self.pk:
            self.tipo = User.Tipo.EXTERNO
        return super().save(*args, **kwargs)
