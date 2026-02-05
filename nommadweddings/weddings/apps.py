from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _

class WeddingsConfig(AppConfig):
    name = "nommadweddings.weddings" # Asegúrate que el path sea correcto según tu estructura
    verbose_name = _("Weddings")

    def ready(self):
        try:
            # Los imports de modelos y signals VAN AQUÍ ADENTRO
            import nommadweddings.weddings.signals  # noqa F401
        except ImportError:
            pass
