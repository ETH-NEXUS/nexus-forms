from forms.models import Form, Review

def forms_list(request):
    """
    Context processor that adds a list of all forms and reviews to the template context.
    This makes the forms and reviews available in all templates.
    """
    if request.user.is_authenticated and request.user.is_staff:
        forms = Form.objects.all().order_by('title')
        reviews = Review.objects.all().order_by('name')
    else:
        forms = []
        reviews = []
    
    return {
        'all_forms': forms,
        'all_reviews': reviews
    }
