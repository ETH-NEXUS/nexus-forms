from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import User, Group
from django.utils.html import format_html
import os

from unfold.admin import ModelAdmin
from .models import DownloadableFile


admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    pass


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


@admin.register(DownloadableFile)
class DownloadableFileAdmin(ModelAdmin):
    list_display = ['name', 'filename_display', 'file_size_display', 'is_active', 'download_link', 'copy_link_button', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at', 'file_size_display', 'download_link', 'copy_link_button']
    
    fieldsets = (
        ('File Information', {
            'fields': ('name', 'slug', 'description', 'is_active')
        }),
        ('File Upload', {
            'fields': ('file', 'file_size_display')
        }),
        ('Metadata', {
            'fields': ('download_link', 'copy_link_button', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def file_size_display(self, obj):
        """Display file size in admin"""
        return obj.get_file_size()
    file_size_display.short_description = 'File Size'
    
    def filename_display(self, obj):
        """Display the actual filename"""
        if obj.file:
            return os.path.basename(obj.file.name)
        return "No file"
    filename_display.short_description = 'Filename'
    
    def download_link(self, obj):
        """Display clickable download link in admin"""
        if obj.pk and obj.is_active:
            url = obj.get_download_url()
            filename = os.path.basename(obj.file.name) if obj.file else "file"
            return format_html(
                '<a href="{}" target="_blank" style="color: #0066cc; text-decoration: underline;">{}</a>', 
                url, filename
            )
        return "Save to generate download link"
    download_link.short_description = 'Download Link'
    
    def copy_link_button(self, obj):
        """Display a button to copy the download URL to clipboard"""
        if obj.pk and obj.is_active:
            url = obj.get_download_url()
            return format_html(
                '''<button type="button" onclick="navigator.clipboard.writeText(window.location.origin + '{}').then(() => {{
                    this.textContent = 'Copied!'; 
                    setTimeout(() => this.textContent = 'Copy Link', 2000);
                }})" style="padding: 4px 8px; background: #417690; color: white; border: none; border-radius: 3px; cursor: pointer;">Copy Link</button>''',
                url
            )
        return "Save to generate link"
    copy_link_button.short_description = 'Copy URL'
    copy_link_button.allow_tags = True