import json

from rest_framework import serializers

from registration.models import Invitation
from .models import Form, Question, FormQuestion, Answer, Submission, AnswerAttachment
from abc import ABC

class CustomFormQuestionListSerializer(serializers.ListSerializer, ABC):
    def to_representation(self, data):
        iterable = data.all().order_by('position')
        result = []
        for item in iterable:
            child_rep = self.child.to_representation(item)
            # Merge the nested question dict with the required property
            # This way, all keys from 'question' and 'required' become top-level keys.
            merged = {**child_rep.get('question', {}), 'required': child_rep.get('required')}
            result.append(merged)
        return result

class FormQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormQuestion
        fields = ('question', 'required')
        depth = 2
        list_serializer_class = CustomFormQuestionListSerializer

class FormSerializer(serializers.ModelSerializer):
    questions = FormQuestionSerializer(source='form_questions', many=True)

    class Meta:
        model = Form
        fields = '__all__'  # This includes the nested questions
        depth = 1
        ref_name = "UniqueFormSerializer"  # Add a unique ref_name here

class AnswerAttachmentSerializer(serializers.ModelSerializer):
    """Serializer for handling file uploads."""
    class Meta:
        model = AnswerAttachment
        fields = ('id', 'answer', 'type', 'value')

class AnswerSerializer(serializers.ModelSerializer):
    """Serializer for answers, including file attachments."""
    attachments = AnswerAttachmentSerializer(many=True, required=False)

    class Meta:
        model = Answer
        fields = ('question', 'value', 'attachments')

    def create(self, validated_data):
        """Create an Answer, including file attachments if provided."""
        attachments_data = validated_data.pop('attachments', [])
        answer = Answer.objects.create(**validated_data)

        for attachment_data in attachments_data:
            AnswerAttachment.objects.create(answer=answer, **attachment_data)


class SubmissionSerializer(serializers.ModelSerializer):
    # Instead of ListField, expect answers as a raw JSON string.
    answers = serializers.CharField(write_only=True)
    invitation = serializers.PrimaryKeyRelatedField(
        queryset=Invitation.objects.all(), required=False
    )
    form = serializers.PrimaryKeyRelatedField(queryset=Form.objects.all())

    class Meta:
        model = Submission
        fields = ('form', 'answers', 'invitation', 'submitted_at')
        read_only_fields = ('submitted_at',)

    def create(self, validated_data):
        request = self.context.get('request')
        user = request.user if request else None

        # Parse the answers from the JSON string.
        answers_str = validated_data.pop('answers', '[]')
        try:
            answers_data = json.loads(answers_str)
        except json.JSONDecodeError:
            raise serializers.ValidationError({"answers": "Invalid JSON format."})

        if not isinstance(answers_data, list):
            raise serializers.ValidationError({"answers": "Expected a list of answers."})

        submission = Submission.objects.create(user=user, **validated_data)

        for i, answer_data in enumerate(answers_data):
            if not isinstance(answer_data, dict):
                raise serializers.ValidationError({"answers": f"Answer at index {i} must be a dictionary."})

            question_id = answer_data.get('question')
            value = answer_data.get('value')
            if question_id is None or value is None:
                raise serializers.ValidationError({"answers": f"Answer at index {i} must include 'question' and 'value'."})

            answer = Answer.objects.create(question_id=question_id, value=value)
            submission.answers.add(answer)

            # Process file uploads for this answer
            file_field_name = f'files.{question_id}'
            if request.FILES:
                for file in request.FILES.getlist(file_field_name):
                    content_type = file.content_type  # e.g. "image/png"
                    # Map the MIME type to the one-character code
                    type_code = AnswerAttachment.TYPE_CHOICES_VALUE_TO_KEY.get(content_type)
                    if not type_code:
                        type_code = 't'  # or handle it differently (e.g., raise an error)
                    AnswerAttachment.objects.create(
                        answer=answer,
                        value=file,
                        type=type_code
                    )

        return submission

