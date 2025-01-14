from core.endpoints import DefaultEndpoint
from drf_auto_endpoint.router import register

from forms.models import Form


@register
class FormEndpoint(DefaultEndpoint):
    model = Form