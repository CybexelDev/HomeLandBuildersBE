
from django.urls import path
from . import views


urlpatterns = [
    path(
        'enquiry/create/',
        views.create_enquiry_api,
        name='create_enquiry_api'
    ),
    path(
        'contact/budget-choices/',
        views.contact_budget_choices_api,
        name='contact_budget_choices_api'
    ),
    path(
        'contact/project-types/',
        views.contact_project_types_api,
        name='contact_project_types_api'
    ),
    path(
        'contact/create/',
        views.create_contact_api,
        name='create_contact_api'
    ),
    path(
        'newsletter/subscribe/',
        views.create_email_subscription_api,
        name='create_email_subscription_api'
    ),
    path(
        'selected-projects/',
        views.SelectedProjectsAPIView.as_view(),
        name='selected-projects-api'
    ),
    path(
        'project-categories/',
        views.ProjectCategoriesAPIView.as_view(),
        name='project-categories-api'
    ),
    path(
        'featured-projects/',
        views.FeaturedProjectsAPIView.as_view(),
        name='featured-projects-api'
    ),
    path(
        'projects/',
        views.AllProjectsAPIView.as_view(),
        name='all-projects-api'
    ),
    path(
        'projects/<uuid:project_id>/',
        views.ProjectDetailAPIView.as_view(),
        name='project-detail-api'
    ),
    path(
        'project-category-statistics/',
        views.CategoryProjectStatisticsAPIView.as_view(),
        name='project-category-statistics'
    ),
]
