from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth import login
from django.utils.timezone import now
from django.http import HttpResponseForbidden
from .models import Invitation
from django.contrib.auth.models import User


def magic_link_login(request):
    token = request.GET.get('token')
    email = request.GET.get('email')

    invitation = get_object_or_404(Invitation, token=token, email=email)

    if invitation.is_used or invitation.is_expired():
        return HttpResponseForbidden("This invitation has expired or already been used.")

    user = get_object_or_404(User, email=invitation.email)
    login(request, user)

    return redirect(invitation.form.get_absolute_url() + f"?invite={token}")
