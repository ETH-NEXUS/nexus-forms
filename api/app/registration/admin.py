from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
import os

from .models import Invitation


@admin.register(Invitation)
class InvitationAdmin(ModelAdmin):
    list_display = ('email', 'form', 'created_at', 'expires_at', 'is_used', 'magic_link_display')
    readonly_fields = ('token', 'created_at', 'expires_at', 'is_used', 'magic_link_display')

    # prevent edits to other fields after creation
    def get_readonly_fields(self, request, obj=None):
        if obj:  # This means the object already exists
            return self.readonly_fields + ('email', 'form')
        return self.readonly_fields

    def magic_link_display(self, obj):
        if obj:
            link = os.getenv('API_URL') + obj.magic_link()
            return format_html(
                '''
                <div class="flex flex-col items-center">
                    <div id="copy-notification-{id}" 
                        class="hidden absolute top-0 right-0 bg-green-500 text-white text-sm px-3 py-1 rounded shadow-lg z-10">
                        Link copied!
                    </div>
                    <div class="flex items-center">
                        <span id="magic-link-{id}" class="mr-4">{link}</span>
                        <button type="button" onclick="copyToClipboard('{link}', 'copy-notification-{id}')" 
                            class="bg-gray-50 dark:bg-gray-800 text-white font-bold py-1 px-3 rounded focus:outline-none focus:ring-2 focus:ring-blue-400 focus:ring-offset-2">
                            Copy
                        </button>
                    </div>
                </div>
                <script>
                function copyToClipboard(text, notificationId) {{
                    navigator.clipboard.writeText(text).then(function() {{
                        const notification = document.getElementById(notificationId);
                        notification.classList.remove('hidden');
                        setTimeout(() => {{
                            notification.classList.add('hidden');
                        }}, 2000);
                    }});
                }}
                </script>
                ''',
                id=obj.pk, link=link
            )
        return "N/A"

    magic_link_display.short_description = "Magic Link"
