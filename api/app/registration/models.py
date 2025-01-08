import uuid

from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords
from datetime import timedelta

from forms.models import Form


def default_expiry():
    return timezone.now() + timedelta(days=7)

class Invitation(models.Model):
    email = models.EmailField(unique=True)
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="invitations")
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(default=default_expiry)
    is_used = models.BooleanField(default=False)
    history = HistoricalRecords()

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"Invitation for {self.email} to form {self.form.title}"

