from django.urls import path
from . import views

urlpatterns = [
    path('', views.poll_list, name='poll_list'),
    path('poll/<int:poll_id>/', views.poll_detail, name='poll_detail'),
    path('poll/<int:poll_id>/vote/', views.vote, name='vote'),
    path('poll/<int:poll_id>/results/', views.poll_results, name='poll_results'),
    path('admin/', views.admin_polls, name='admin_polls'),
    path('admin/add/', views.admin_add_poll, name='admin_add_poll'),
    path('admin/edit/<int:poll_id>/', views.admin_edit_poll, name='admin_edit_poll'),
    path('admin/delete/<int:poll_id>/', views.admin_delete_poll, name='admin_delete_poll'),
    path('admin/toggle/<int:poll_id>/', views.admin_toggle_poll, name='admin_toggle_poll'),
]
