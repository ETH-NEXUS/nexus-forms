from rest_framework import serializers

from registration.models import Invitation


class InvitationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Invitation
        fields = "__all__"