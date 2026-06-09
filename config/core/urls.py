from django.urls import path
from . import views
from . import safety_views

urlpatterns = [
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('contractors_list/', views.contractors_list, name='contractors_list'),
    path('add_contractor/', views.add_contractor, name='add_contractor'),
    path('contractor/update/<int:id>/', views.update_contractor, name='update_contractor'),
    path('contractor/delete/<int:id>/', views.contractor_delete, name='contractor_delete'),
    path('contractor/view/<int:id>/', views.view_contractor, name='view_contractor'),

    path('contractors/logs/', views.logs, name='logs'),

    path('device/list/', views.device_list, name='device_list'),
    path('device/create-device', views.device_view, name='device_add'),
    path('device/update/<int:id>/', views.device_edit, name='device_edit'),
    path('device/delete/<int:id>/', views.device_delete, name='device_delete'),
    path('device/status-api/', views.device_status_api, name='device_status_api'),

    path('contractors/reports/', views.reports, name="reports"),
    path('contractor/block-override/', views.block_contractor_override, name='block_contractor_override'),

    # Safety
    path('safety/dashboard/', safety_views.safety_dashboard, name='safety_dashboard'),
    path('safety/contractors/', safety_views.safety_contractors, name='safety_contractors'),
    path('safety/contractor/view/<int:id>/', safety_views.safety_contractors_view, name='safety_contractors_view'),
    path('safety/contractor/reports/', safety_views.safety_contractors_report, name='safety_contractors_report'),
    path('contractor/report/create/', safety_views.contractor_report_create, name='contractor_report_create'),
]
