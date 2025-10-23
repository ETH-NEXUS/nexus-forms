import json
from django.forms.widgets import Widget
from django.template import loader
from django.utils.safestring import mark_safe


class SelectOptionsWidget(Widget):
    template_name = 'admin/widgets/select_options.html'

    def __init__(self, attrs=None):
        super().__init__(attrs)
        self.attrs = {} if attrs is None else attrs.copy()

    def render(self, name, value, attrs=None, renderer=None):
        if value is None:
            value = {'options': []}
        elif isinstance(value, str):
            try:
                value = json.loads(value)
            except:
                value = {'options': []}

        # Handle case where value is a list (backwards compatibility with bad data)
        if isinstance(value, list):
            value = {'options': value}

        if not isinstance(value, dict) or 'options' not in value:
            value = {'options': []}

        # Ensure each option has label and value
        options = []
        for option in value.get('options', []):
            if isinstance(option, dict) and 'label' in option and 'value' in option:
                options.append(option)

        final_attrs = self.build_attrs(self.attrs, attrs)
        if attrs:
            final_attrs.update(attrs)

        context = {
            'widget': {
                'name': name,
                'value': json.dumps({'options': options}),
                'attrs': final_attrs,
            }
        }
        return mark_safe(loader.render_to_string(self.template_name, context))

    def value_from_datadict(self, data, files, name):
        """Extract value from form data and return as JSON string for JSONField"""
        value = data.get(name, None)
        if value:
            # If it's already a string (JSON), return it as-is
            if isinstance(value, str):
                return value
            # If it's a dict (shouldn't happen normally), convert to JSON string
            elif isinstance(value, dict):
                return json.dumps(value)
        # Return empty dict as JSON string
        return json.dumps({'options': []})

    class Media:
        css = {
            'all': ('admin/css/select_options.css',)
        }
        js = ('admin/js/select_options.js',)
