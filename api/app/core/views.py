import os
from django.http import HttpResponseForbidden, HttpResponse, Http404
from django.views.static import serve
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import DownloadableFile


class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        user = request.user
        return Response({'username': user.username, 'email': user.email, 'is_staff': user.is_staff})


def admin_protected_media(request, path, document_root=None):
    # Check that the user is authenticated and is a staff member (or superuser)
    if not request.user.is_authenticated or not request.user.is_staff:
        return HttpResponseForbidden("You are not allowed to access this file.")
    return serve(request, path, document_root=document_root)


def download_static_file(request, filename):
    """
    Serve files for download based on database entries.
    Only serves active files from the DownloadableFile model.
    """
    # Get file from database
    file_obj = get_object_or_404(DownloadableFile, slug=filename, is_active=True)
    
    # Get the full file path
    file_path = file_obj.file.path
    
    # Check if file exists on filesystem
    if not os.path.exists(file_path):
        raise Http404("File not found on filesystem")
    
    # Open and serve the file
    with open(file_path, 'rb') as f:
        response = HttpResponse(f.read(), content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
        return response
