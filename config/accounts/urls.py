from django.urls import path
from . import views

urlpatterns = [
    path('', views.loading),
    path("sync-all/", views.sync_all_endpoint, name="sync_all_endpoint"),
    path('login/', views.login_view, name='login_view')
]