from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.urls import reverse
from unfold.forms import UserCreationForm

from .forms import InviteForm
from .models import Invitation


def send_invite(request):
    if request.method == 'POST':
        form = InviteForm(request.POST)
        if form.is_valid():
            # Create an invitation
            email = form.cleaned_data['email']
            invitation, created = Invitation.objects.get_or_create(email=email)

            # Generate the invite link
            invite_link = request.build_absolute_uri(
                reverse('register_with_invite', kwargs={'token': invitation.token})
            )

            # Send the invite email
            send_mail(
                subject='You are invited to join our site!',
                message=f'Use the following link to register: {invite_link}',
                from_email='noreply@yourdomain.com',
                recipient_list=[email],
                fail_silently=False,
            )
            return redirect('success_page')  # Replace with a success page
    else:
        form = InviteForm()
    return render(request, 'send_invite.html', {'form': form})


def register_with_invite(request, token):
    invitation = get_object_or_404(Invitation, token=token, is_used=False)

    if invitation.is_expired():
        return render(request, 'invite_expired.html')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = invitation.email
            user.save()
            invitation.is_used = True
            invitation.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register_with_invite.html', {'form': form, 'email': invitation.email})