from core.endpoints import DefaultEndpoint
from registration.models import Invitation
from drf_auto_endpoint.router import register

@register
class InvitationEndpoint(DefaultEndpoint):
    model = Invitation
