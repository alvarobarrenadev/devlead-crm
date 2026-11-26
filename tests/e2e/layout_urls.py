"""Test-only URLconf that renders the application shell with sample markup."""

from django.contrib.auth.decorators import login_not_required
from django.http import HttpResponse
from django.template import RequestContext, Template
from django.urls import include, path

SAMPLE = Template(
    """{% extends "base.html" %}{% load ui %}
{% block title %}Muestra{% endblock %}
{% block breadcrumb %}<li>Muestra</li>{% endblock %}
{% block page_title %}Página de muestra{% endblock %}
{% block header_actions %}<a class="btn btn--primary btn--header" href="#">{% icon "plus" %}
<span class="btn__label">Nueva acción</span></a>{% endblock %}
{% block content %}<div class="stack"><div class="grid-kpi5">
{% for i in "12345" %}<div class="kpi"><div class="kpi__label">Indicador</div>
<div class="kpi__value">16</div></div>{% endfor %}</div></div>{% endblock %}"""
)


@login_not_required
def sample(request):
    return HttpResponse(SAMPLE.render(RequestContext(request, {})))


urlpatterns = [
    path("sample/", sample),
    path("", include("apps.accounts.urls")),
    path("", include("apps.core.urls")),
]
