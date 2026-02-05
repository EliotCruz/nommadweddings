from django.contrib import admin
from nommadweddings.weddings.models import Wedding, ServiceItem, Payment, PreviewImage, \
    Comment, PackageTypes, PlanService, WeddingForm, MasterFormTemplate
from django.utils.html import format_html
# weddings/admin.py
from unfold.admin import ModelAdmin, TabularInline

class ServiceItemInline(TabularInline): # Permite editar los estatus desde la misma vista de la Boda
    model = ServiceItem
    extra = 0

@admin.register(Wedding)
class WeddingAdmin(ModelAdmin):
    inlines = [ServiceItemInline] # <--- Esto es clave para la eficiencia del Admin
    list_display = ("name", "client", "plan", "date")
    list_filter = ("plan", "date")

@admin.register(Payment)
class PaymentAdmin(ModelAdmin):
    list_display = ["wedding", "amount", "is_completed", "created_at"]
    list_filter = ["is_completed"]

@admin.register(ServiceItem)
class ServiceItemAdmin(ModelAdmin):
    pass

@admin.register(PreviewImage)
class PreviewImageAdmin(ModelAdmin):
    pass


@admin.register(Comment)
class CommentAdmin(ModelAdmin):
    pass

@admin.register(PackageTypes)
class PackageTypesAdmin(ModelAdmin):
    pass

@admin.register(PlanService)
class PlanServiceAdmin(ModelAdmin):
    pass


@admin.register(MasterFormTemplate)
class MasterFormTemplateAdmin(ModelAdmin):
    # Eliminamos 'modified' para que solo use campos que sí existen
    list_display = ("name", "is_active")

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(WeddingForm)
class WeddingFormAdmin(ModelAdmin):
    # Definimos que el campo de respuestas sea de solo lectura
    readonly_fields = ["display_responses_report", "wedding"]

    # Excluimos los campos crudos para que no se puedan editar
    exclude = ["responses", "schema"]

    def display_responses_report(self, obj):
        """Genera una tabla legible cruzando Schema y Responses"""
        if not obj.responses:
            return "Aún no hay respuestas registradas."

        # Extraemos las preguntas del esquema
        questions = obj.schema.get("questions", [])
        html = '<div class="overflow-x-auto"><table class="w-full text-left border-collapse">'
        html += '<thead class="bg-gray-50"><tr>'
        html += '<th class="p-2 border">Pregunta</th><th class="p-2 border">Respuesta</th>'
        html += '</tr></thead><tbody>'

        for q in questions:
            q_id = q.get("id")
            # Obtenemos la etiqueta en español (puedes ajustar según idioma)
            label = q.get("label", {}).get("es", q_id)
            # Buscamos la respuesta en el JSON de respuestas
            answer = obj.responses.get(q_id, "---")

            html += f'<tr>'
            html += f'<td class="p-2 border font-semibold text-gray-700">{label}</td>'
            html += f'<td class="p-2 border text-gray-900">{answer}</td>'
            html += f'</tr>'

        html += '</tbody></table></div>'

        return format_html(html)

    # Personalizamos el título del campo en el Admin
    display_responses_report.short_description = "Reporte de Respuestas (Solo Lectura)"
