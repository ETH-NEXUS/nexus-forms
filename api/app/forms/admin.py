from typing import Any

from django import forms
from django.contrib import admin
from django.contrib.admin import widgets as admin_widgets
from django.urls import reverse
from django.templatetags.static import static
from django.utils.safestring import mark_safe
from simple_history.admin import SimpleHistoryAdmin
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    Question,
    Answer,
    AnswerAttachment,
    Form,
    Submission
)
from .widgets import SelectOptionsWidget


class CustomAdminMixin:
    """Mixin to inject custom CSS and JS into the admin panel."""

    class Media:
        css = {
            "all": (static("admin/css/custom.css"),)
        }
        js = (static("admin/js/custom.js"),)


# Define the available file type choices
FILE_TYPE_CHOICES = [
    ("text/plain", "Text (TXT)"),
    ("application/pdf", "PDF Document"),
    ("image/jpeg", "JPEG Image"),
    ("image/png", "PNG Image"),
    ("image/gif", "GIF Image"),
    ("image/svg+xml", "SVG Image"),
    ("video/mp4", "MP4 Video"),
    ("application/x-ssh-key", "SSH Public Key"),
]


class QuestionAdminForm(forms.ModelForm):
    allowed_file_types = forms.MultipleChoiceField(
        choices=FILE_TYPE_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text="Select allowed file types if this question is of type 'file'."
    )

    class Meta:
        model = Question
        fields = '__all__'
        widgets = {
            'meta': SelectOptionsWidget(),
        }

    class Media:
        js = ('admin/js/jquery.init.js',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and isinstance(self.instance.allowed_file_types, list):
            self.fields['allowed_file_types'].initial = self.instance.allowed_file_types

        # Add JavaScript to show/hide file types field based on question type
        self.fields['type'].widget.attrs['onchange'] = 'handleTypeChange(this);'
        # Add inline JavaScript to the form
        self.fields['type'].widget.attrs['data-script'] = '''
            <script>
            function handleTypeChange(select) {
                var fileTypesDiv = document.querySelector('.field-allowed_file_types');
                if (fileTypesDiv) {
                    fileTypesDiv.style.display = select.value === 'file' ? 'block' : 'none';
                }
            }
            // Run on page load
            document.addEventListener('DOMContentLoaded', function() {
                var typeSelect = document.querySelector('#id_type');
                if (typeSelect) {
                    handleTypeChange(typeSelect);
                }
            });
            </script>
        '''

    def clean_allowed_file_types(self):
        """Ensure that allowed_file_types is stored as a list."""
        return self.cleaned_data.get('allowed_file_types', [])


@admin.register(Question)
class QuestionAdmin(SimpleHistoryAdmin, ModelAdmin, CustomAdminMixin):
    form = QuestionAdminForm
    list_display = ('edit', 'rendered_label', 'rendered_description', 'type', 'metadata', 'allowed_file_types_display')
    search_fields = ('label', 'description')

    def edit(self, obj):
        return '✍️'

    def rendered_label(self, obj):
        return '<div>%s<div>' % obj.label_rendered

    rendered_label.short_description = 'Label'

    def rendered_description(self, obj):
        return '<div>%s<div>' % obj.description_rendered

    rendered_description.short_description = 'Description'

    def allowed_file_types_display(self, obj):
        """Display allowed file types in list view."""
        return ', '.join(obj.allowed_file_types) if obj.allowed_file_types else "None"

    allowed_file_types_display.short_description = "Allowed File Types"

    def get_model_perms(self, request):
        """ Hide this model from the admin menu. """
        return {}


class AnswerAnswerAttachmentAdminInline(TabularInline):
    model = AnswerAttachment
    extra = 0

    def has_add_permission(self, request, obj):
        return False

    def has_change_permission(self, request, obj):
        return False


@admin.register(Answer)
class AnswerAdmin(SimpleHistoryAdmin, ModelAdmin):
    list_display = ('id', 'question', 'value')
    search_fields = ('value', 'question__label')
    inlines = (AnswerAnswerAttachmentAdminInline,)

    def get_model_perms(self, request):
        """ Hide this model from the admin menu. """
        return {}


@admin.register(AnswerAttachment)
class AnswerAttachmentAdmin(ModelAdmin):
    list_display = ('id', 'answer', 'type', 'value')
    search_fields = ('answer__value',)

    def get_model_perms(self, request):
        """ Hide this model from the admin menu. """
        return {}


class ImageAdmin(ModelAdmin):
    list_display = ('name', 'get_img', 'get_url')

    def get_url(self, obj):
        return obj.image.url

    get_url.short_description = 'url'

    def get_img(self, obj):
        return f"<img height='100' src='{self.get_url(obj)}'>"

    get_img.short_description = 'Image'
    get_img.allow_tags = True


class FormQuestionAdmin(ModelAdmin):
    list_display = ('id', 'form', 'question', 'position')
    list_filter = ('form',)


class FormAdminForm(forms.ModelForm):
    def __init__(self, *args: Any, instance=None, **kwargs: Any) -> None:
        super().__init__(*args, instance=instance, **kwargs)
        kwargs['is_new_instance'] = not bool(instance)
        self._meta.is_new_instance = not bool(instance)

    class Meta:
        model = Form
        widgets = {
            'introduction': admin_widgets.AdminTextareaWidget
        }
        exclude = ()
        is_new_instance = True


class QuestionAdminInline(TabularInline):
    model = Form.questions.through
    ordering = ('position',)
    autocomplete_fields = ('question',)
    extra = 0


@admin.register(Form)
class FormAdmin(SimpleHistoryAdmin, ModelAdmin, CustomAdminMixin):
    list_display = ('title', 'slug')
    form = FormAdminForm
    inlines = (QuestionAdminInline,)

    # Ensure this model is visible in the admin
    def get_model_perms(self, request):
        return super().get_model_perms(request)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)


class AnswerInline(TabularInline):
    """ Inline to display Answers inside a Submission """
    model = Submission.answers.through  # ManyToMany relationship
    extra = 0
    can_delete = False
    fields = ['get_question', 'answer_value']  # Only show question and answer value
    autocomplete_fields = ['answer']  # Enable autocomplete for large datasets

    def get_readonly_fields(self, request, obj=None):
        """ Make answers readonly to avoid unintended edits from SubmissionAdmin """
        return ['get_question', 'answer_value']

    def get_question(self, obj):
        """ Display the related question for each answer """
        return obj.answer.question.label

    get_question.short_description = 'Question'

    def answer_value(self, obj):
        """ Show the actual answer value or file link with a link to the answer object """
        answer = obj.answer
        # Get the admin URL for the answer object
        answer_admin_url = reverse('admin:forms_answer_change', args=[answer.id])
        
        if answer.question.type == 'file':
            attachments = answer.answer_attachments.all()
            if attachments:
                links = [f'<a href="{att.value.url}" target="_blank">{att.value.name}</a>' for att in attachments]
                return mark_safe(f'<a href="{answer_admin_url}">' + '<br>'.join(links) + '</a>')
        
        # For non-file answers, wrap the value in a link to the answer admin page
        return mark_safe(f'<a href="{answer_admin_url}">{answer.value}</a>')

    answer_value.short_description = 'Answer'
    answer_value.allow_tags = True

    def has_change_permission(self, request, obj=None):
        """ Disable editing of answer objects """
        return False


@admin.register(Submission)
class SubmissionAdmin(SimpleHistoryAdmin, ModelAdmin):
    list_display = ('id', 'form', 'user', 'submitted_at')
    list_filter = ('form', 'submitted_at')
    search_fields = ('user__username', 'form__title')
    inlines = [AnswerInline]
    exclude = ('answers',)

    # Ensure this model is visible in the admin
    def get_model_perms(self, request):
        return super().get_model_perms(request)

    def get_readonly_fields(self, request, obj=None):
        """ Make fields readonly in Submission to prevent accidental edits """
        return ['form', 'user', 'invitation', 'submitted_at']
