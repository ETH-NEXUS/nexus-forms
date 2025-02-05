from typing import Any

from django import forms
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from django.contrib.admin import widgets as admin_widgets
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    Question,
    Answer,
    AnswerAttachment,
    Image,
    FormQuestion,
    Form,
    Submission
)


@admin.register(Question)
class QuestionAdmin(SimpleHistoryAdmin,ModelAdmin):
    list_display = ('edit', 'rendered_label', 'rendered_description', 'type', 'metadata')
    search_fields = ('label', 'description')

    def edit(self, obj):
        return '✍️'

    def rendered_label(self, obj):
        return '<div>%s<div>' % obj.label_rendered
    rendered_label.short_description = 'Label'

    def rendered_description(self, obj):
        return '<div>%s<div>' % obj.description_rendered
    rendered_description.short_description = 'Description'

    class Meta:
        help_texts = {
            'metadata': 'this is supportive'
        }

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

@admin.register(AnswerAttachment)
class AnswerAttachmentAdmin(ModelAdmin):
    list_display = ('id', 'answer', 'type', 'value')
    search_fields = ('answer__value',)

@admin.register(Image)
class ImageAdmin(ModelAdmin):
    list_display = ('name', 'get_img', 'get_url')

    def get_url(self, obj):
        return obj.image.url
    get_url.short_description = 'url'

    def get_img(self, obj):
        return f"<img height='100' src='{self.get_url(obj)}'>"
    get_img.short_description = 'Image'
    get_img.allow_tags = True

@admin.register(FormQuestion)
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
class FormAdmin(SimpleHistoryAdmin, ModelAdmin):
    list_display = ('slug', 'title')
    form = FormAdminForm
    inlines = (QuestionAdminInline,)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

class AnswerInline(TabularInline):
    """ Inline to display Answers inside a Submission """
    model = Submission.answers.through  # ManyToMany relationship
    extra = 0
    autocomplete_fields = ['answer']  # Enable autocomplete for large datasets

    def get_readonly_fields(self, request, obj=None):
        """ Make answers readonly to avoid unintended edits from SubmissionAdmin """
        return ['get_question', 'answer_value']

    def get_question(self, obj):
        """ Display the related question for each answer """
        return obj.answer.question.label_rendered  # Rendered Markdown label
    get_question.short_description = 'Question'

    def answer_value(self, obj):
        """ Show the actual answer value """
        return obj.answer.value
    answer_value.short_description = 'Answer'

@admin.register(Submission)
class SubmissionAdmin(ModelAdmin):
    list_display = ('id', 'form', 'user', 'submitted_at')
    list_filter = ('form', 'submitted_at')
    search_fields = ('user__username', 'form__title')
    inlines = [AnswerInline]
    exclude = ('answers',)

    def get_readonly_fields(self, request, obj=None):
        """ Make fields readonly in Submission to prevent accidental edits """
        return ['form', 'user', 'submitted_at']