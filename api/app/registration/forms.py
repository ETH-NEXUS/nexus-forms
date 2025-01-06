from django import forms

from registration.models import Invitation


class InviteForm(forms.ModelForm):
    class Meta:
        model = Invitation
        fields = ['email']
