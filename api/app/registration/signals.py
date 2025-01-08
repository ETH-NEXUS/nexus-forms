from django.db.models.signals import post_save
from django.core.mail import send_mail
from django.urls import reverse
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Invitation
import logging

logger = logging.getLogger('email_debug')


@receiver(post_save, sender=Invitation)
def send_invitation_email(sender, instance, created, **kwargs):
    if created:
        user, created = User.objects.get_or_create(email=instance.email)
        if created:
            # Set a default username for the user (you may adjust this as needed)
            user.username = instance.email.split('@')[0]
            user.set_unusable_password()  # The user won't have a password
            user.save()

        # Generate the magic link
        magic_link = f"{reverse('magic_link_login')}?token={instance.token}&email={instance.email}"

        # Email content
        subject = "You're invited to fill out a form"
        message = f"Click the link below to access the form:\n\n{magic_link}"
        from_email = "no-reply@example.com"
        recipient_list = [instance.email]

        # Log the email content for debugging
        logger.debug(
            f"Sending email: \nSubject: {subject}\nMessage: {message}\nFrom: {from_email}\nTo: {recipient_list}")

        # Send the email
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=True,
        )
