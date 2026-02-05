import uuid
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from nommadweddings.system.models.base import BaseModel

class PlanTypes(models.TextChoices):
    PHOTO = "PHO", "Only Photos"
    VIDEO = "VID", "Only Videos"
    FULL = "FUL", "Photos and Videos"


class DeliveryStatus(models.TextChoices):
    PENDING = "1", "Pendiente"
    IN_PROGRESS = "2", "En Edición"
    READY = "3", "Listo para Entrega"
    DELIVERED = "4", "Entregado"


class PackageTypes(BaseModel):
    name = models.CharField(_("Nombre"), max_length=500)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    translated_name = models.CharField(_("Nombre Traducido"), max_length=500, blank=True)
    time_count = models.CharField(_("Duración"), max_length=200, blank=True)
    _is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name if self.time_count == "0" else f"{self.name} - {self.time_count}"


class PlanService(BaseModel):
    plan_type = models.CharField(max_length=30, choices=PlanTypes.choices)
    name = models.CharField(_("Nombre del Plan"), max_length=500)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(_("Descripción del Plan"))
    packages = models.ManyToManyField(PackageTypes, related_name="plans")
    _is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.get_plan_type_display()} - {self.name}"




class Wedding(BaseModel):
    uuid = models.UUIDField(
        "Identificador Único",
        unique=True,
        editable=False,
        default=uuid.uuid4

    )
    client = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wedding"
    )
    name = models.CharField("Nombre del Evento", max_length=255)
    date = models.DateField("Fecha de la Boda")
    plan = models.ForeignKey(PlanService, on_delete=models.SET_NULL, null=True)
    location = models.CharField("Lugar del Evento", max_length=255)
    gallery_url = models.URLField("Link Galería Externa", blank=True)
    whatsapp_number = models.CharField("WhatsApp (ej: 521...)", max_length=20)
    photo = models.ImageField("Foto de perfil", upload_to="weddings/%Y/%m/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.date}"


class ServiceItem(BaseModel):
    """Representa cada entregable (Foto STD, Video Boda, etc.)"""
    wedding = models.ForeignKey(Wedding, on_delete=models.CASCADE, related_name="services")
    name = models.CharField(max_length=100)
    status = models.CharField(
        max_length=4,
        choices=DeliveryStatus.choices,
        default=DeliveryStatus.PENDING,
    )

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"

class Payment(BaseModel):
    wedding = models.ForeignKey(Wedding, on_delete=models.CASCADE, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.CharField("Concepto", max_length=255)
    proof = models.ImageField("Comprobante", upload_to="payments/%Y/%m/", blank=True)
    is_completed = models.BooleanField("Pago Liquidado", default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class PreviewImage(BaseModel):
    """Fotos de avance (máximo 10 recomendadas)"""
    wedding = models.ForeignKey(Wedding, on_delete=models.CASCADE, related_name="previews")
    image = models.ImageField(upload_to="previews/%Y/%m/")
    caption = models.CharField(max_length=100, blank=True)
    url = models.URLField("Link Externo", blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Preview for {self.wedding.name} - {self.caption or 'No Caption'}"


class Comment(BaseModel):
    wedding = models.ForeignKey(Wedding, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField( verbose_name="Comentario")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)


from django.db import models
from nommadweddings.system.models.base import BaseModel


class WeddingForm(BaseModel):
    wedding = models.OneToOneField(
        "weddings.Wedding",
        on_delete=models.CASCADE,
        related_name="dynamic_form"
    )

    # Estructura del formulario (Preguntas, tipos, opciones en ES/EN)
    schema = models.JSONField(
        default=dict,
        help_text="Define preguntas, tipos e idiomas"
    )

    # Valores capturados (Respuestas de los novios)
    responses = models.JSONField(
        default=dict,
        blank=True,
        help_text="Respuestas de los novios"
    )

    completed = models.BooleanField(default=False)

    def __str__(self):
        return f"Formulario - {self.wedding.name} - {self.wedding.date} - {self.wedding.client.first_name}"


class MasterFormTemplate(BaseModel):
    name = models.CharField("Nombre de la Plantilla", max_length=255, default="Plantilla Estándar")
    schema = models.JSONField("Estructura", default=dict)
    is_active = models.BooleanField("¿Es la plantilla activa?", default=True)

    # Añade esto para rastrear cambios
    updated_at = models.DateTimeField("Última modificación", auto_now=True)

    class Meta:
        verbose_name = "Formulario Maestro"
        verbose_name_plural = "Formularios Maestros"


