from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.conf import settings
from django.http import HttpResponseForbidden
from django.views.static import serve

class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, format=None):
        user = request.user
        return Response({'username': user.username, 'email': user.email})


def admin_protected_media(request, path, document_root=None):
    # Check that the user is authenticated and is a staff member (or superuser)
    if not request.user.is_authenticated or not request.user.is_staff:
        return HttpResponseForbidden("You are not allowed to access this file.")
    return serve(request, path, document_root=document_root)