from . import views 
from django.urls import path
app_name = 'home'
urlpatterns = [
    path('', views.home, name='home'),
    path('home', views.home, name='home'),
    path('maintenance', views.maintenance, name='maintenance'),
    path('help_installation', views.help_install, name='help_install'),
    path('user_guide', views.GuideMeteoView.as_view(), name='user_guide'),
]

urlpatterns += [
    path("crm/status/", views.crm_status_view, name="crm_status"),
]
