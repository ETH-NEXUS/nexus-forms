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
            import json
            try:
                value = json.loads(value)
            except:
                value = {'options': []}

        if not isinstance(value, dict) or 'options' not in value:
            value = {'options': []}

        # Ensure each option has label and value
        options = []
        for option in value.get('options', []):
            if isinstance(option, dict) and 'label' in option and 'value' in option:
                options.append(option)

        context = {
            'widget': {
                'name': name,
                'value': json.dumps(options),
                'attrs': self.build_attrs(self.attrs, attrs),
            }
        }
        return mark_safe(loader.render_to_string(self.template_name, context))

    class Media:
        css = {
            'all': ('admin/css/select_options.css',)
        }
        js = ('admin/js/select_options.js',)
