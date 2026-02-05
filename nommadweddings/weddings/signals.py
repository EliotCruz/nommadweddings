# weddings/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Wedding, ServiceItem
from .models import Wedding, WeddingForm, MasterFormTemplate

@receiver(post_save, sender=Wedding)
def create_wedding_services(sender, instance, created, **kwargs):
    if created and instance.plan:
        # Accedemos a los paquetes vinculados al plan de la boda
        plan_packages = instance.plan.packages.all()

        for package in plan_packages:
            ServiceItem.objects.create(
                wedding=instance,
                name=package.name,  # O package.translated_name según prefieras
                status="PEN"  # DeliveryStatus.PENDING
            )


@receiver(post_save, sender=Wedding)
def initialize_wedding_assets(sender, instance, created, **kwargs):
    if created:
        # Buscamos el maestro activo
        master = MasterFormTemplate.objects.filter(is_active=True).first()

        if master:
            # Creamos el formulario de la boda con la "foto" actual del maestro
            WeddingForm.objects.get_or_create(
                wedding=instance,
                defaults={
                    'schema': master.schema,
                    'responses': {}
                }
            )
        else:
            # Opcional: Log o notificación de que no hay plantilla activa
            print("Advertencia: No se encontró una plantilla maestra activa.")
