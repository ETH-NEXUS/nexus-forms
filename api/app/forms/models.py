import mimetypes
from os.path import join

from django.contrib.auth.models import User
from django.db import models
from django.db.models import UniqueConstraint
from markdownfield.models import MarkdownField, RenderedMarkdownField
from markdownfield.validators import VALIDATOR_NULL
from simple_history.models import HistoricalRecords, HistoricForeignKey


def file_path(instance, filename):
    return join(instance.__class__.__name__, str(instance.id), filename)


class Question(models.Model):
    QUESTION_TYPE_CHOICES = (
        ('string', 'string'),
        ('integer', 'integer'),
        ('float', 'float'),
        ('file', 'file'),
        ('single_select', 'single_select'),
        ('multiple_select', 'multiple_select'),
        ('approve_with_comment', 'approve_with_comment'),
        ('text_block', 'text_block'),
    )

    label = MarkdownField(rendered_field='label_rendered', validator=VALIDATOR_NULL)
    label_rendered = RenderedMarkdownField()
    description = MarkdownField(blank=True, null=True, rendered_field='description_rendered',
                                validator=VALIDATOR_NULL)
    description_rendered = RenderedMarkdownField()
    type = models.CharField(max_length=50, choices=QUESTION_TYPE_CHOICES)

    # New field for allowed file types
    allowed_file_types = models.JSONField(default=list, blank=True)

    metadata = models.JSONField(default=dict, blank=True)
    history = HistoricalRecords()

    def __str__(self):
        ret = self.label
        if self.type == 'file':
            ret += f" ({self.type}: Allowed types: {', '.join(self.allowed_file_types)})"
        elif self.type in ['float', 'single_select', 'multiple_select']:
            ret += f" ({self.type}: {self.metadata})"
        else:
            ret += f" ({self.type})"
        return ret


class Answer(models.Model):
    related_name = 'answers'
    question = HistoricForeignKey(Question, on_delete=models.RESTRICT)
    value = models.JSONField()
    history = HistoricalRecords()


class AnswerAttachment(models.Model):
    related_name = 'answer_attachments'
    answer = HistoricForeignKey(Answer, related_name=related_name, on_delete=models.PROTECT)

    TYPE_CHOICES = (
        ('t', 'text/plain'),
        ('p', 'application/pdf'),
        ('j', 'image/jpeg'),
        ('n', 'image/png'),
        ('g', 'image/gif'),
        ('s', 'image/svg+xml'),
        ('v', 'video/mp4'),
        ('u', 'application/x-ssh-key'),
    )
    mimetypes.add_type("application/x-ssh-key", ".pub")

    TYPE_CHOICES_KEY_TO_VALUE = dict(TYPE_CHOICES)
    TYPE_CHOICES_VALUE_TO_KEY = {v: k for k, v in TYPE_CHOICES}

    type = models.CharField(max_length=1, choices=TYPE_CHOICES)
    value = models.FileField(upload_to=file_path)
    history = HistoricalRecords()

    def save(self, *args, **kwargs):
        # Check if file type is allowed for the related question
        allowed_types = self.answer.question.allowed_file_types
        file_mime_type, _ = mimetypes.guess_type(self.value.name)

        if allowed_types and file_mime_type not in allowed_types:
            raise ValueError(f"File type {file_mime_type} is not allowed for this question.")

        if self.pk is None:
            tmp = self.value
            self.value = None
            super(AnswerAttachment, self).save(*args, **kwargs)
            self.value = tmp
            super(AnswerAttachment, self).save(update_fields=['value'])
        else:
            super(AnswerAttachment, self).save(*args, **kwargs)


class Image(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='images')


class FormQuestion(models.Model):
    related_name = 'form_questions'
    form = HistoricForeignKey('Form', related_name=related_name, on_delete=models.RESTRICT)
    question = HistoricForeignKey(Question, related_name=related_name, on_delete=models.RESTRICT)
    position = models.PositiveSmallIntegerField()
    required = models.BooleanField(default=True)
    history = HistoricalRecords()

    class Meta:
        # Ensures that no form has two or more identical questions and that all positions of a form are unique.
        constraints = [UniqueConstraint(
            name='unique__question',
            fields=('form_id', 'question_id'),
        )]

    def validate_unique(self, exclude=None):
        # Let the database handle it because it is superior (can do it in a DEFERRED mode).
        super().validate_unique(exclude='unique__question_position')

    def __str__(self):
        return f"{self.form} <=> {self.question}"


class Form(models.Model):
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True, null=True)
    introduction = MarkdownField(null=True, rendered_field='introduction_rendered', validator=VALIDATOR_NULL)
    introduction_rendered = RenderedMarkdownField(null=True)
    questions = models.ManyToManyField('Question', through='FormQuestion', blank=True)
    history = HistoricalRecords()

    def save(self, *args, **kwargs):
        # If no slug is provided, set it to the instance's ID after it is first saved.
        if not self.slug:
            super().save(*args, **kwargs)  # Save first to get the ID
            self.slug = str(self.id)
            self.save(update_fields=['slug'])  # Update the slug field

        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"/{self.slug}/"

    def __str__(self):
        return self.title


class Submission(models.Model):
    form = HistoricForeignKey('Form', related_name='submissions', on_delete=models.RESTRICT)
    user = HistoricForeignKey(User, related_name='submissions', on_delete=models.CASCADE)
    # Use a lazy reference to the Invitation model
    invitation = models.OneToOneField(
        'registration.Invitation',  # Use a string instead of importing Invitation directly
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='submission'
    )
    answers = models.ManyToManyField('Answer', blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"Submission by {self.user} for {self.form} on {self.submitted_at}"

    class Meta:
        constraints = [
            UniqueConstraint(
                name='unique__invitation_submission',
                fields=['invitation'],
            )
        ]


class Review(models.Model):
    form = HistoricForeignKey('Form', related_name='reviews', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = MarkdownField(blank=True, null=True, rendered_field='description_rendered',
                                validator=VALIDATOR_NULL)
    description_rendered = RenderedMarkdownField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"Review: {self.name} for {self.form}"


class ReviewColumn(models.Model):
    COLUMN_TYPE_CHOICES = (
        ('string', 'String'),
        ('boolean', 'Boolean'),
        ('select', 'Select (Dropdown)'),
    )
    review = HistoricForeignKey(Review, related_name='columns', on_delete=models.CASCADE)
    label = models.CharField(max_length=255)
    position = models.PositiveSmallIntegerField()
    type = models.CharField(
        max_length=10,
        choices=COLUMN_TYPE_CHOICES,
        default='boolean',
        help_text="Select the type for this column: string, boolean, or select."
    )
    metadata = models.JSONField(default=dict, blank=True, help_text="For select type, store dropdown options here.")
    history = HistoricalRecords()

    class Meta:
        ordering = ['position']
        constraints = [
            UniqueConstraint(
                name='unique_review_column_position',
                fields=('review_id', 'position'),
            )
        ]

    def __str__(self):
        return f"{self.label} (Column {self.position})"


class ReviewEntry(models.Model):
    submission = HistoricForeignKey('Submission', related_name='review_entries', on_delete=models.CASCADE)
    column = HistoricForeignKey(ReviewColumn, related_name='review_entries', on_delete=models.CASCADE)
    content = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    history = HistoricalRecords()

    class Meta:
        constraints = [
            UniqueConstraint(
                name='unique_review_submission_column',
                fields=('submission_id', 'column_id'),
            )
        ]

    def __str__(self):
        return f"Review entry for {self.submission} in {self.column}"
