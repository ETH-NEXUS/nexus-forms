from typing import Any

from django import forms
from django.contrib import admin
from django.contrib.admin import widgets as admin_widgets
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, get_object_or_404, redirect
from django.templatetags.static import static
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from simple_history.admin import SimpleHistoryAdmin
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    Question,
    Answer,
    AnswerAttachment,
    Form,
    Submission, Review, ReviewColumn, ReviewEntry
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
            'metadata': SelectOptionsWidget(),
            'description': admin_widgets.AdminTextareaWidget,
        }

    class Media:
        js = (
            'admin/js/jquery.init.js',
            'admin/js/question-type-handler.js',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and isinstance(self.instance.allowed_file_types, list):
            self.fields['allowed_file_types'].initial = self.instance.allowed_file_types

        # Apply the SelectOptionsWidget to the metadata field
        self.fields['metadata'].widget = SelectOptionsWidget()

        # Update label and help text for metadata field
        self.fields['metadata'].label = 'Options (for select questions)'
        self.fields['metadata'].help_text = 'Add options for single_select and multiple_select questions using the editor below. This field is hidden for other question types.'

        # Add data attribute to track initial question type for JavaScript
        current_type = self.instance.type if self.instance and self.instance.pk else None
        if current_type:
            self.fields['type'].widget.attrs['data-initial-type'] = current_type

        # Note: Field visibility on load and change is handled in custom.js via addEventListener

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
        return mark_safe('<div>%s</div>' % obj.label_rendered)

    rendered_label.short_description = 'Label'

    def rendered_description(self, obj):
        return mark_safe('<div>%s</div>' % obj.description_rendered)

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
    form = FormAdminForm
    list_display = ('title', 'slug')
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


class ReviewColumnAdminForm(forms.ModelForm):
    class Meta:
        model = ReviewColumn
        fields = '__all__'
        widgets = {
            'metadata': SelectOptionsWidget(),
        }

    class Media:
        js = ('admin/js/review-column-handler.js',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply the SelectOptionsWidget to the metadata field
        self.fields['metadata'].widget = SelectOptionsWidget()
        self.fields['metadata'].label = 'Dropdown Options'
        self.fields['metadata'].help_text = 'Add options for select (dropdown) columns. This field is only used when type is "Select".'


class ReviewColumnInline(TabularInline):
    model = ReviewColumn
    form = ReviewColumnAdminForm
    extra = 0
    ordering = ('position',)


class ReviewEntryInline(TabularInline):
    model = ReviewEntry
    extra = 0
    readonly_fields = ('submission', 'created_at', 'updated_at')
    fields = ('submission', 'content', 'created_at', 'updated_at')
    can_delete = False
    max_num = 0  # Prevent adding new entries manually


@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ('name', 'form', 'created_at', 'updated_at')
    search_fields = ('name', 'form__title')
    list_filter = ('created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')

    inlines = [ReviewColumnInline]

    def get_inlines(self, request, obj=None):
        if obj:
            return [ReviewColumnInline]
        return []

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:review_id>/table/',
                self.admin_site.admin_view(self.review_table_view),
                name='forms_review_table'
            ),
            path(
                '<int:review_id>/save/',
                self.admin_site.admin_view(self.save_review),
                name='forms_save_review'
            ),
        ]
        return custom_urls + urls

    def view_review_table(self, obj):
        return format_html(
            '<a class="button" href="{}">View Table</a>',
            reverse('admin:forms_review_table', args=[obj.pk])
        )

    view_review_table.short_description = 'Review Table'

    def review_table_view(self, request, review_id):
        review = get_object_or_404(Review, id=review_id)
        columns = review.columns.all().order_by('position')
        review_entries = ReviewEntry.objects.filter(column__review=review).select_related('submission', 'column')

        header_row = [col.label for col in columns]

        rows = []
        for submission in Submission.objects.filter(form=review.form):
            row_data = []
            # Create a mapping of column position to entry for the submission
            entry_map = {entry.column.position: entry for entry in review_entries if entry.submission == submission}

            for col in columns:
                entry = entry_map.get(col.position)
                if entry:
                    if col.type == "string":
                        cell = {
                            'entry_id': entry.id,
                            'value': str(entry.content) if entry.content is not None else "",
                            'type': 'string',
                            'column_id': col.id,
                        }
                    elif col.type == "boolean":
                        cell = {
                            'entry_id': entry.id,
                            'value': bool(entry.content),
                            'type': 'boolean',
                            'column_id': col.id,
                        }
                    elif col.type == "select":
                        # Get options from metadata
                        options = col.metadata.get('options', []) if isinstance(col.metadata, dict) else []
                        cell = {
                            'entry_id': entry.id,
                            'value': str(entry.content) if entry.content is not None else "",
                            'type': 'select',
                            'column_id': col.id,
                            'options': options,
                        }
                else:
                    # Default values for new entries
                    if col.type == "select":
                        options = col.metadata.get('options', []) if isinstance(col.metadata, dict) else []
                        default_value = ""
                    elif col.type == "boolean":
                        default_value = False
                    else:
                        default_value = ""

                    cell = {
                        'entry_id': "",
                        'value': default_value,
                        'type': col.type,
                        'column_id': col.id,
                    }

                    if col.type == "select":
                        cell['options'] = options

                row_data.append(cell)

            email = submission.user.email if submission.user else "No email"
            rows.append({
                'submission': submission,
                'email': email,
                'date': submission.submitted_at.strftime('%Y-%m-%d %H:%M:%S'),
                'data': row_data,
            })

        context = {
            **self.admin_site.each_context(request),
            'title': f'Review Table: {review.name}',
            'review': review,
            'header_row': header_row,
            'rows': rows,
            'opts': self.model._meta,
        }

        return render(request, 'admin/review_table.html', context)

    def save_review(self, request, review_id):
        review = get_object_or_404(Review, id=review_id)
        if request.method == 'POST':
            columns = review.columns.all()
            submissions = Submission.objects.filter(form=review.form)
            for submission in submissions:
                for col in columns:
                    key = f"content_{submission.id}_{col.id}"
                    if col.type == "boolean":
                        # For checkboxes, absence means unchecked
                        value = True if key in request.POST else False
                    elif col.type == "select":
                        # For select dropdowns, get the selected value
                        value = request.POST.get(key, "")
                    else:
                        # For text/string columns, default to empty string
                        value = request.POST.get(key, "")
                    entry, created = ReviewEntry.objects.get_or_create(
                        submission=submission,
                        column=col,
                        defaults={'content': value}
                    )
                    if not created:
                        entry.content = value
                        entry.save()
            return redirect('admin:forms_review_table', review_id=review.id)
        return redirect('admin:forms_review_table', review_id=review.id)


@admin.register(ReviewColumn)
class ReviewColumnAdmin(ModelAdmin):
    list_display = ('label', 'review', 'position')
    search_fields = ('label', 'review__name')
    list_filter = ('review',)
    ordering = ('review', 'position')

    inlines = [ReviewEntryInline]

    def get_model_perms(self, request):
        """ Hide this model from the admin menu. """
        return {}


@admin.register(ReviewEntry)
class ReviewEntryAdmin(ModelAdmin):
    list_display = ('column', 'submission', 'created_at', 'updated_at')
    list_filter = ('column', 'created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    fields = ('column', 'submission', 'content', 'created_at', 'updated_at')

    def get_model_perms(self, request):
        """ Hide this model from the admin menu. """
        return {}


class ReviewTableAdmin(ModelAdmin):
    list_display = ('name', 'form', 'created_at', 'updated_at', 'view_review_table')
    search_fields = ('name', 'form__name')
    list_filter = ('created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    inlines = []

    def get_inlines(self, request, obj=None):
        if obj:
            return [ReviewColumnInline, ReviewEntryInline]
        return []

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:review_id>/table/',
                self.admin_site.admin_view(self.review_table_view),
                name='forms_review_table',
            ),
        ]
        return custom_urls + urls

    def view_review_table(self, obj):
        return format_html(
            '<a class="button" href="{}">View Table</a>',
            reverse('admin:forms_review_table', args=[obj.pk])
        )

    view_review_table.short_description = 'Review Table'

    @staff_member_required
    def review_table_view(self, request, review_id):
        review = get_object_or_404(Review, id=review_id)
        columns = review.columns.all().order_by('position')
        entries = review.entries.all().select_related('submission')

        header_row = [col.label for col in columns]

        rows = []
        for entry in entries:
            row = []
            for col in columns:
                value = entry.content.get(str(col.position), "")
                row.append(value)
            rows.append({
                'entry': entry,
                'data': row
            })

        context = {
            **self.admin_site.each_context(request),
            'title': f'Review Table: {review.name}',
            'review': review,
            'header_row': header_row,
            'rows': rows,
            'opts': self.model._meta,
        }

        return render(request, 'admin/forms/review_table.html', context)
