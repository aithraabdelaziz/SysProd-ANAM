from django.urls import get_resolver
from django.utils.module_loading import import_string

def list_views():
    resolver = get_resolver()
    all_views = []

    def extract_patterns(urlpatterns, prefix=''):
        for p in urlpatterns:
            if hasattr(p, 'url_patterns'):
                # Include()
                extract_patterns(p.url_patterns, prefix + str(p.pattern))
            else:
                view = p.callback
                if hasattr(view, 'view_class'):
                    # Class-based view
                    view_name = view.view_class.__name__
                else:
                    # Function-based view
                    view_name = view.__name__

                all_views.append({
                    'url': prefix + str(p.pattern),
                    'view': view_name,
                    'module': view.__module__,
                    'http_methods': getattr(view, 'http_method_names', ['GET'])
                })
    extract_patterns(resolver.url_patterns)
    return all_views

def get_template_name(view):
    if hasattr(view, 'view_class') and hasattr(view.view_class, 'template_name'):
        return view.view_class.template_name
    elif hasattr(view, 'template_name'):
        return view.template_name
    return "Non détecté"

