from django.contrib import messages
from django.contrib.auth.mixins import AccessMixin
from django.http import HttpResponseRedirect
from django.http import JsonResponse
from django.shortcuts import redirect

from nommadweddings.utils.request_process import is_ajax


class AjaxableResponseMixin:
    """
    Mixin para agregar soporte AJAX a un formulario.
    Debe ser usado con un objeto basado en un FormView (p.e. CreateView)
    """

    def form_invalid(self, form):
        response = super().form_invalid(form)
        if is_ajax(self.request):
            return JsonResponse(form.errors, status=400)
        return response

    def form_valid(self, form):
        # We make sure to call the parent's form_valid() method because
        # it might do some processing (in the case of CreateView, it will
        # call form.save() for example).
        response = super().form_valid(form)
        if is_ajax(self.request):
            data = {
                "pk": self.object.pk,
            }
            return JsonResponse(data)
        return response

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        data = {
            "pk": self.object.pk,
            "description": f"{self.object}",
        }
        success_url = self.get_success_url()
        self.object.delete()
        if is_ajax(request):
            return JsonResponse(data)
        return HttpResponseRedirect(success_url)



class InternoMixin(AccessMixin):
    """
    Mixin para verificar que el usuario esté autenticado y sea interno
    """
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.is_interno or request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)
        return redirect("home:home_view")


class ExternoMixin(AccessMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.is_externo or request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)
        return redirect("home:home_view")


class AjaxOnlyMixin:
    """
    Mixin para verificar que la petición sea AJAX
    """

    def dispatch(self, request, *args, **kwargs):
        if not is_ajax(request):
            return redirect("home:home_view")
        return super().dispatch(request, *args, **kwargs)


class JSONResponseMixin:
    """
    A mixin that can be used to render a JSON response.
    """

    def render_to_json_response(self, context, **response_kwargs):
        """
        Returns a JSON response, transforming 'context' to make the payload.
        """
        return JsonResponse(self.get_data(context), **response_kwargs)

    def get_data(self, context, **kwargs):
        """
        Returns an object that will be serialized as JSON by json.dumps().
        """
        return context
