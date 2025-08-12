import uuid
import os
from django.db import models
from django.urls import reverse


def upload_to_public_files(instance, filename):
    """Upload files to media/public/files directory"""
    return os.path.join('public', 'files', filename)


class DownloadableFile(models.Model):
    """Model for files that can be downloaded via admin interface"""
    
    name = models.CharField(max_length=255, help_text="Display name for the file")
    slug = models.SlugField(unique=True, help_text="URL-friendly identifier for downloads")
    file = models.FileField(upload_to=upload_to_public_files, help_text="Select file to upload")
    description = models.TextField(blank=True, help_text="Optional description of the file")
    is_active = models.BooleanField(default=True, help_text="Whether this file is available for download")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Downloadable File"
        verbose_name_plural = "Downloadable Files"
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    def get_download_url(self):
        """Get the download URL for this file"""
        return reverse('download-file', kwargs={'filename': self.slug})
    
    def get_file_size(self):
        """Get file size in a human readable format"""
        if self.file:
            size = self.file.size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} TB"
        return "Unknown"