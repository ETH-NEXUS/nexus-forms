from django.utils import timezone

from rest_framework.generics import RetrieveAPIView, CreateAPIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound

from .models import Form, Submission
from .serializers import FormSerializer, SubmissionSerializer


class FormRetrieveView(RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = FormSerializer
    lookup_field = 'slug'  # DRF will look up the form by its slug

    def get_queryset(self):
        now = timezone.now()

        if self.request.user.is_superuser:
            # Admins can access all forms without restrictions
            return Form.objects.all()

        # Filter forms that have an active invitation for the current user
        return Form.objects.filter(
            invitations__email=self.request.user.email,
            invitations__expires_at__gt=now,
            invitations__is_used=False
        ).distinct()

    def get_object(self):
        # Use the filtered queryset to try to retrieve the form
        queryset = self.get_queryset()
        slug = self.kwargs.get(self.lookup_field)
        obj = queryset.filter(slug=slug).first()

        if not obj:
            if self.request.user.is_superuser:
                # If user is admin but no form matches the slug, return a normal 404.
                raise NotFound(detail="Form not found.", code=404)

            # If no active invitation is found for the given form and user,
            # raise a NotFound exception with a custom error message.
            raise NotFound(detail="No active invitation found for this form. Please check your invitation link or contact support.", code=404)

        self.check_object_permissions(self.request, obj)
        return obj


class SubmissionCreateView(CreateAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Submission.objects.all()
    serializer_class = SubmissionSerializer
    parser_classes = (MultiPartParser, FormParser)

    # If you prefer to assign the user here instead of in the serializer, you can override perform_create:
    # def perform_create(self, serializer):
    #     serializer.save(user=self.request.user)
