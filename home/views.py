from django.shortcuts import render

def home(request):
    return render(request, 'home/dashboard.html')
def maintenance(request):
    return render(request, 'maintenance_page.html')
def help_install(request):
    return render(request, 'help/help_installation.html')

from django.views.generic import TemplateView

class GuideMeteoView(TemplateView):
    template_name = 'help/user_guide.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = "Guide d'Utilisation Météorologique"
        return context

import os
from django.conf import settings
from xml.etree import ElementTree as ET

from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test


@user_passes_test(lambda u: u.is_staff)
@login_required
def crm_status_view(request):
    xml_path = os.path.join(settings.MEDIA_ROOT, "crm/cluster_status.xml")

    if not os.path.exists(xml_path):
        return render(request, "crm/status.html", {
            "error": "Fichier crm_mon indisponible"
        })

    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
    except Exception as e:
        return render(request, "crm/status.html", {
            "error": f"Erreur de lecture XML : {e}"
        })

    # ======================
    # SUMMARY
    # ======================
    summary_node = root.find("summary")

    summary = {
        "stack": summary_node.find("stack").get("type"),
        "dc": summary_node.find("current_dc").get("name"),
        "with_quorum": summary_node.find("current_dc").get("with_quorum") == "true",
        "maintenance": summary_node.find("cluster_options").get("maintenance-mode") == "true",
    }

    last_update = summary_node.find("last_update").get("time")

    # ======================
    # NODES
    # ======================
    nodes = []
    for node in root.findall("./nodes/node"):
        nodes.append({
            "name": node.get("name"),
            "online": node.get("online") == "true",
            "is_dc": node.get("is_dc") == "true",
            "health": node.get("health"),
            "resources": int(node.get("resources_running", 0)),
        })

    # ======================
    # RESOURCES (non-clone)
    # ======================
    resources = []
    for res in root.findall("./resources/resource"):
        node = res.find("node")
        resources.append({
            "id": res.get("id"),
            "agent": res.get("resource_agent"),
            "role": res.get("role"),
            "node": node.get("name") if node is not None else "-",
        })

    # ======================
    # CLONES (DRBD, MS, etc.)
    # ======================
    clones = []
    for clone in root.findall("./resources/clone"):
        children = []
        for res in clone.findall("resource"):
            node = res.find("node")
            children.append({
                "id": res.get("id"),
                "role": res.get("role"),
                "node": node.get("name") if node is not None else "-",
            })

        clones.append({
            "id": clone.get("id"),
            "children": children,
        })

    # ======================
    # RENDER
    # ======================
    return render(request, "crm/status.html", {
        "summary": summary,
        "last_update": last_update,
        "nodes": nodes,
        "resources": resources,
        "clones": clones,
    })
