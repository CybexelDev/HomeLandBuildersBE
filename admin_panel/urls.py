from django.urls import path

from . import views


urlpatterns = [
    path(
        'login/',
        views.superuser_login,
        name='superuser_login'
    ),
    path(
        'logout/',
        views.superuser_logout,
        name='superuser_logout'
    ),

    path(
        'dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    path(
        'projects/',
        views.project_dashboard,
        name='project_dashboard'
    ),

    # Project CRUD
    path('projects/list/', views.project_list, name='project_list'),
    path('projects/add/', views.project_create, name='project_create'),
    path('projects/<uuid:project_id>/', views.project_detail, name='project_detail'),
    path('projects/<uuid:project_id>/edit/', views.project_edit, name='project_edit'),
    path('projects/<uuid:project_id>/delete/', views.project_delete, name='project_delete'),

    # Category management
    path(
        'project-categories/',
        views.project_category_list,
        name='project_categories'
    ),
    path(
        'admin-panel/categories/',
        views.project_taxonomies,
        name='project_taxonomies'
    ),

    path(
        'project-categories/<int:category_id>/delete/',
        views.project_category_delete,
        name='project_category_delete'
    ),
    path(
        'admin-panel/subscriptions/',
        views.admin_subscriptions,
        name='admin_subscriptions'
    ),
    path(
        'subscriptions/<int:pk>/delete/',
        views.subscription_delete,
        name='subscription_delete'
    ),
    path(
        'admin-panel/enquiries/',
        views.enquiry_list,
        name='enquiry_list'
    ),
    path(
        'admin-panel/contacts/',
        views.contact_list,
        name='contact_list'
    ),  
    path(
        'enquiries/<int:pk>/delete/',
        views.enquiry_delete,
        name='enquiry_delete'
    ),

    path(
        'contacts/<int:pk>/delete/',
        views.contact_delete,
        name='contact_delete'
    ),

]