

from django.urls import path
from .views import (services_view, about_us_view, contact_us_view, portfolio_view, home_view, status_client_view,
                    testimonial_view, wedding_form_view)
app_name = "weddings"

urlpatterns = [
    path("", home_view, name="home"),

    path("services/", services_view, name="services"),
    # path("", TemplateView.as_view(template_name="pages/home.html"), name="home"),
    path("about/", about_us_view, name="about"),
    path("contact/", contact_us_view, name="contact"),
    path("portfolio/", portfolio_view, name="portfolio"),
    path("status-client/", status_client_view, name="status_client"),
    path("testimonials/", testimonial_view, name="testimonial"),
    path("planning-form/", wedding_form_view, name="weddingform"),

]
