from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Invitation


@admin.register(Invitation)
class InvitationAdmin(ModelAdmin):
    list_display = ('email', 'form', 'created_at', 'expires_at', 'is_used', 'token')
    readonly_fields = ('token', 'created_at', 'expires_at', 'is_used')

    # prevent edits to other fields after creation
    def get_readonly_fields(self, request, obj=None):
        if obj:  # This means the object already exists
            return self.readonly_fields + ('email', 'form')
        return self.readonly_fields
