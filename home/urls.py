from . import views 
from django.urls import path
app_name = 'home'
urlpatterns = [
    path('', views.home, name='home'),
    path('home', views.home, name='home'),
    path('maintenance', views.maintenance, name='maintenance'),
    path('help_installation', views.help_install, name='help_install'),
]

urlpatterns = [
    path("cluster/", views.cluster_status_page, name="cluster_status"),
    path("cluster/api/", views.cluster_status_api, name="cluster_status_api"),
]