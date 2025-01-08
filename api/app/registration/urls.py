from django.urls import path
from .views import magic_link_login

urlpatterns = [
    path('magic-link/', magic_link_login, name='magic_link_login'),
]
