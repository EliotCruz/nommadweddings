from django.shortcuts import render
from django.urls import reverse
from django.views.generic import DetailView, TemplateView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.shortcuts import redirect
from .forms import CommentForm
from .models import Wedding, PlanService, PreviewImage, Comment, WeddingForm
from collections import defaultdict


class HomeView(TemplateView):
    template_name = "weddings/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Traemos los planes activos para mostrarlos en el landing
        plans_qs = (
            PlanService.objects
            .filter(_is_active=True)
            .prefetch_related('packages')
            .order_by('created_at')
        )
        grouped = defaultdict(list)
        for plan in plans_qs:
            grouped[plan.get_plan_type_display()].append(plan)

        context["plans"] = [
            {"plan": plan_type, "data": plans}
            for plan_type, plans in grouped.items()
        ]
        context["portfolio"] = PreviewImage.objects.filter(is_active=True).order_by('-created_at')
        context["comments"] = Comment.objects.filter(is_active=True).order_by('-created_at')

        return context

home_view = HomeView.as_view()


class ServicesView(TemplateView):
    template_name = "weddings/services.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Traemos los planes activos para mostrarlos en la página de servicios
        #context["plans"] = PlanService.objects.filter(_is_active=True).prefetch_related('packages')
        plans_qs = (
            PlanService.objects
            .filter(_is_active=True)
            .prefetch_related('packages')
            .order_by('created_at')
        )
        grouped = defaultdict(list)
        for plan in plans_qs:
            grouped[plan.get_plan_type_display()].append(plan)

        context["plans"] = [
            {"plan": plan_type, "data": plans}
            for plan_type, plans in grouped.items()
        ]
        return context

services_view = ServicesView.as_view()


class AboutUsView(TemplateView):
    template_name = "weddings/about_us.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["plans"] = PlanService.objects.filter(_is_active=True).prefetch_related('packages')

        return context

about_us_view = AboutUsView.as_view()


class ContactView(TemplateView):
    template_name = "weddings/contact_us.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["plans"] = PlanService.objects.filter(_is_active=True).prefetch_related('packages')

        return context

contact_us_view = ContactView.as_view()


class PortfolioView(TemplateView):
    template_name = "weddings/portfolio.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["portfolio"] = PreviewImage.objects.filter(is_active=True).order_by('-created_at')

        return context

portfolio_view = PortfolioView.as_view()


# Create your views here.
class StatusClientView(LoginRequiredMixin, DetailView):
    model = Wedding
    template_name = "weddings/status_client.html"  # Tu plantilla personalizada


    def get_object(self):
        # Recuperamos la boda vinculada al usuario logueado
        # Usamos select_related para traer los servicios y optimizar el query
        return Wedding.objects.select_related('plan').get(client=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Aquí calcularemos el progreso para la barra de tu plantilla
        services = self.object.services.all()
        total = services.count()
        done = services.filter(status="DONE").count()

        context["progress_percentage"] = (done / total * 100) if total > 0 else 0
        context["services"] = services
        return context

status_client_view = StatusClientView.as_view()


class TestimonialView(LoginRequiredMixin, CreateView):
    template_name = "weddings/testimonial.html"
    model = Comment
    form_class = CommentForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["comentario"] = Comment.objects.filter(wedding__client=self.request.user)
        return context

    def form_valid(self, form):
        comment = form.save(commit=False)
        comment.author = self.request.user
        comment.wedding = Wedding.objects.get(client=self.request.user)
        comment.is_active = False  # Testimonios nuevos inactivos
        comment.save()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("weddings:status_client")

testimonial_view = TestimonialView.as_view()


class WeddingFormView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = WeddingForm
    template_name = "weddings/wedding_form.html"
    context_object_name = "wedding_form"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["completed"] = self.get_object().completed
        return context

    def test_func(self):
        """Seguridad: El usuario solo puede ver el formulario de SU boda"""
        obj = self.get_object()
        return obj.wedding.client == self.request.user

    def get_object(self, queryset=None):
        """Recuperamos el formulario clonado para esta boda específica"""
        return WeddingForm.objects.get(wedding__client=self.request.user)

    def post(self, request, *args, **kwargs):
        """Procesamos el guardado de las respuestas en el JSONField"""
        form_obj = self.get_object()

        # Filtramos el POST para extraer solo las respuestas (prefijo q_)
        # Estructura del JSON: {"id_pregunta": "valor_respuesta"}
        responses = {}
        for key, value in request.POST.items():
            if key.startswith("q_"):
                field_id = key.replace("q_", "")
                # Manejamos opciones múltiples (checkboxes) como listas
                val_list = request.POST.getlist(key)
                responses[field_id] = val_list if len(val_list) > 1 else value

        form_obj.responses = responses
        form_obj.completed = True
        form_obj.save()

        messages.success(request, "¡Cuestionario guardado con éxito!")
        return redirect("weddings:weddingform")

wedding_form_view = WeddingFormView.as_view()
