from django.shortcuts import render

def home(request):
    return render(request, 'home/dashboard.html')
def maintenance(request):
    return render(request, 'maintenance_page.html')
def help_install(request):
    return render(request, 'home/help_installation.html')

import subprocess
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required


def parse_crm_status(output: str):
    data = {
        "summary": {},
        "nodes": [],
        "resources": [],
    }

    lines = output.splitlines()
    section = None

    for line in lines:
        line = line.rstrip()

        # Summary
        if "Stack:" in line:
            data["summary"]["stack"] = line.split("Stack:")[1].strip()

        if "Current DC:" in line:
            data["summary"]["dc"] = line.split("Current DC:")[1].split(" ")[0]

        if "nodes configured" in line:
            data["summary"]["nodes_configured"] = line.strip()

        if "resource instances configured" in line:
            data["summary"]["resources_configured"] = line.strip()

        # Sections
        if line.startswith("Node List:"):
            section = "nodes"
            continue

        if line.startswith("Full List of Resources:"):
            section = "resources"
            continue

        # Nodes
        if section == "nodes" and "Online:" in line:
            nodes = line.split("[")[1].split("]")[0]
            data["nodes"] = nodes.split()

        # Resources
        if section == "resources" and "*" in line:
            clean = line.replace("*", "").strip()

            # Exemple:
            # gunicorn_sysprod (systemd:sysprod): Started sysprod1
            parts = clean.split(":")
            name = parts[0].strip()

            status = clean
            node = None

            if "Started" in clean:
                node = clean.split("Started")[1].strip()

            if "Promoted" in clean:
                node = clean.split("Promoted")[1].strip()

            data["resources"].append(
                {
                    "name": name,
                    "raw": clean,
                    "node": node,
                    "status": "OK" if "Started" in clean or "Promoted" in clean else "WARN",
                }
            )

    return data


@login_required
def cluster_status_page(request):
    return render(request, "home/cluster_status.html")


@login_required
def cluster_status_api(request):
    try:
        #result = subprocess.run(
        #    #["sudo", "crm", "status"],
        #    ["sudo", "/usr/sbin/crm", "status"]
        #    capture_output=True,
        #    text=True,
        #    timeout=5,
        #)
        result = subprocess.run(
          ["sudo", "/usr/sbin/crm", "status"],
          capture_output=True,
          text=True,
          timeout=5,
          env={
              "HOME": "/var/lib/www-data",
              "XDG_CACHE_HOME": "/var/lib/www-data/.cache",
          },
        )
        raw_output = result.stdout
        cluster = parse_crm_status(raw_output)

        return JsonResponse(
            {
                "success": True,
                "cluster": cluster,
                "raw_output": raw_output,
            }
        )

    except Exception as e:
        return JsonResponse(
            {
                "success": False,
                "error": str(e),
            },
            status=500,
        )
