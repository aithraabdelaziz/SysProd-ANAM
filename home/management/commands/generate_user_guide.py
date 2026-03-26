from django.core.management.base import BaseCommand
from wagtail.models import Page
from django.template.loader import render_to_string
from django.conf import settings
import os

class Command(BaseCommand):
    help = "Génère un guide utilisateur HTML interactif pour toutes les pages Wagtail"

    def handle(self, *args, **options):
        pages = Page.objects.live().public()
        page_docs = []

        for page in pages:
            specific = page.specific
            content_preview = ""
            # Essayons d'extraire le contenu StreamField si présent
            if hasattr(specific, 'content'):
                try:
                    # Concatène le rendu texte des blocks
                    blocks = []
                    for block in specific.content:
                        blocks.append(str(block.value))
                    content_preview = "\n".join(blocks)
                except Exception:
                    content_preview = str(specific.content)
            
            page_docs.append({
                'title': page.title,
                'slug': page.slug,
                'type': specific.__class__.__name__,
                'blocks': content_preview
            })

        # Chemin de sortie
        output_dir = os.path.join(settings.BASE_DIR, 'home/templates/generated_help')
        os.makedirs(output_dir, exist_ok=True)
        output_file = os.path.join(output_dir, 'user_guide.html')

        # Rendu template
        html = render_to_string('user_guide_template.html', {'pages': page_docs})

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

        self.stdout.write(self.style.SUCCESS(f"Guide utilisateur généré : {output_file}"))

