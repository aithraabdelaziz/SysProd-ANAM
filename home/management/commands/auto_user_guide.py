from django.core.management.base import BaseCommand
from django.template.loader import render_to_string
from django.conf import settings
import os
from home.utils import list_views, get_template_name

class Command(BaseCommand):
    help = "Génère un guide HTML de toutes les views Django"

    def handle(self, *args, **options):
        views = list_views()
        # Ajouter le template détecté
        for v in views:
            v['template_name'] = get_template_name(v)

        output_dir = os.path.join(settings.BASE_DIR, 'home/templates/generated_help')
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, 'views_guide.html')

        html = render_to_string('views_guide_template.html', {'views': views})

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

        self.stdout.write(self.style.SUCCESS(f"Guide des vues généré : {output_file}"))

