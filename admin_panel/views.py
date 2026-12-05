from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import user_passes_test
import json
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Count
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)
from django.views.decorators.http import require_POST
from .models import (
    Project,
    ProjectCategory,
    StructuralNarrativeFeature,
    StructuralImageFeature,
    ProjectFeatures,
)
from .forms import (
    ProjectForm,
    ProjectCategoryForm,
    ProjectFeaturesForm,
    NarrativeFormSet,
    StructuralImageFormSet,
    ProjectImageFormSet,
    ProjectFeatureItemFormSet,
)


def superuser_login(request):

    if request.user.is_authenticated and request.user.is_superuser:

        return redirect('admin_dashboard')

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:

            messages.error(
                request,
                'Please enter username and password.'
            )

            return render(request, 'login.html')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if user.is_active and user.is_superuser:

                login(request, user)

                messages.success(
                    request,
                    'Login successful.'
                )

                return redirect('admin_dashboard')

            else:

                messages.error(
                    request,
                    'Only active superusers are allowed to log in.'
                )

        else:

            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(
        request,
        'login.html'
    )


def superuser_logout(request):

    if request.method == 'POST':

        logout(request)

        messages.success(
            request,
            'Logged out successfully.'
        )

    return redirect('superuser_login')


def is_superuser(user):

    return user.is_authenticated and user.is_active and user.is_superuser


# views.py

import json
from datetime import date

from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone

from .models import (
    Project,
    ProjectCategory,
    Enquiry,
    Contact,
    EmailSubscription,
)


def is_superuser(user):
    return (
        user.is_authenticated
        and user.is_active
        and user.is_superuser
    )


def get_last_six_months():
    """Return the current month and previous five months."""
    today = timezone.localdate()

    months = []

    for offset in range(5, -1, -1):
        month_index = today.month - offset
        year = today.year

        while month_index <= 0:
            month_index += 12
            year -= 1

        months.append(date(year, month_index, 1))

    return months


def get_monthly_counts(queryset, months):
    """Count records by month for the dashboard chart."""
    first_month = months[0]

    monthly_data = (
        queryset.filter(created_at__date__gte=first_month)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Count('pk'))
        .order_by('month')
    )

    counts = {
        item['month'].date().replace(day=1): item['total']
        for item in monthly_data
    }

    return [counts.get(month, 0) for month in months]


@user_passes_test(is_superuser, login_url='superuser_login')
def admin_dashboard(request):

    # -----------------------------
    # SUMMARY COUNTS
    # -----------------------------

    total_projects = Project.objects.count()

    completed_projects = Project.objects.filter(
        status='completed'
    ).count()

    ongoing_projects = Project.objects.filter(
        status='inprogress'
    ).count()

    total_enquiries = Enquiry.objects.count()

    total_contacts = Contact.objects.count()

    total_subscriptions = EmailSubscription.objects.count()

    active_subscriptions = EmailSubscription.objects.filter(
        is_active=True
    ).count()

    inactive_subscriptions = EmailSubscription.objects.filter(
        is_active=False
    ).count()

    total_categories = ProjectCategory.objects.count()

    # -----------------------------
    # RECENT PROJECTS
    # -----------------------------

    recent_projects = Project.objects.select_related(
        'category'
    ).order_by('-created_at')[:5]

    # -----------------------------
    # RECENT ACTIVITY / NOTIFICATIONS
    # -----------------------------

    notifications = []

    for enquiry in Enquiry.objects.select_related(
        'project_type'
    ).order_by('-created_at')[:5]:

        notifications.append({
            'type': 'Enquiry',
            'title': 'New enquiry received',
            'description': (
                f'{enquiry.full_name} submitted an enquiry '
                f'for {enquiry.project_type.name}.'
            ),
            'created_at': enquiry.created_at,
            'icon': 'fa-clipboard-list',
            'color': 'blue',
            'url': 'admin_enquiries',
        })

    for contact in Contact.objects.select_related(
        'project_type'
    ).order_by('-created_at')[:5]:

        notifications.append({
            'type': 'Contact',
            'title': 'New contact request',
            'description': (
                f'{contact.full_name} submitted a contact request.'
            ),
            'created_at': contact.created_at,
            'icon': 'fa-address-book',
            'color': 'purple',
            'url': 'admin_contacts',
        })

    for subscription in EmailSubscription.objects.order_by(
        '-created_at'
    )[:5]:

        notifications.append({
            'type': 'Subscription',
            'title': 'New email subscription',
            'description': f'{subscription.email} subscribed.',
            'created_at': subscription.created_at,
            'icon': 'fa-envelope',
            'color': 'green',
            'url': 'admin_subscriptions',
        })

    for project in Project.objects.order_by('-created_at')[:5]:

        notifications.append({
            'type': 'Project',
            'title': 'New project added',
            'description': f'{project.title} was added.',
            'created_at': project.created_at,
            'icon': 'fa-building',
            'color': 'orange',
            'url': 'project_list',
        })

    notifications.sort(
        key=lambda item: item['created_at'],
        reverse=True
    )

    notifications = notifications[:10]

    # -----------------------------
    # MONTHLY GRAPH DATA
    # -----------------------------

    months = get_last_six_months()

    month_labels = [
        month.strftime('%b %Y')
        for month in months
    ]

    monthly_enquiries = get_monthly_counts(
        Enquiry.objects.all(),
        months
    )

    monthly_contacts = get_monthly_counts(
        Contact.objects.all(),
        months
    )

    monthly_subscriptions = get_monthly_counts(
        EmailSubscription.objects.all(),
        months
    )

    monthly_projects = get_monthly_counts(
        Project.objects.all(),
        months
    )

    chart_data = {
        'labels': month_labels,
        'enquiries': monthly_enquiries,
        'contacts': monthly_contacts,
        'subscriptions': monthly_subscriptions,
        'projects': monthly_projects,
    }

    # -----------------------------
    # DASHBOARD CONTEXT
    # -----------------------------

    context = {
        'total_projects': total_projects,
        'completed_projects': completed_projects,
        'ongoing_projects': ongoing_projects,
        'total_enquiries': total_enquiries,
        'total_contacts': total_contacts,
        'total_subscriptions': total_subscriptions,
        'active_subscriptions': active_subscriptions,
        'inactive_subscriptions': inactive_subscriptions,
        'total_categories': total_categories,

        'recent_projects': recent_projects,
        'notifications': notifications,

        'chart_data': json.dumps(chart_data),
    }

    return render(
        request,
        'dashboard.html',
        context
    )



def save_nested_features(instance, features, model, relation_field):

    getattr(instance, 'features').all().delete()

    for feature in features:

        model.objects.create(
            **{
                relation_field: instance,
                'name': feature['name'].strip(),
                'value': feature['value'].strip(),
            }
        )


def project_dashboard_context():

    return {
        'total_projects': Project.objects.count(),

        'completed_projects': Project.objects.filter(
            status='completed'
        ).count(),

        'inprogress_projects': Project.objects.filter(
            status='inprogress'
        ).count(),

        'total_categories': ProjectCategory.objects.count(),

        'recent_projects': Project.objects.select_related(
            'category'
        ).order_by('-created_at')[:5],
    }


@user_passes_test(
    is_superuser,
    login_url='superuser_login'
)
def project_dashboard(request):

    context = project_dashboard_context()

    return render(
        request,
        'projects/project_list.html',
        context
    )


@user_passes_test(
    is_superuser,
    login_url='superuser_login'
)
def project_list(request):

    projects = Project.objects.select_related(
        'category'
    ).all()

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '').strip()
    category = request.GET.get('category', '').strip()

    if search:

        projects = projects.filter(
            Q(title__icontains=search) |
            Q(city__icontains=search) |
            Q(category__name__icontains=search)
        )

    if status in ['completed', 'inprogress']:

        projects = projects.filter(status=status)

    if category:

        projects = projects.filter(category_id=category)

    paginator = Paginator(projects, 10)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    context = {
        **project_dashboard_context(),
        'page_obj': page_obj,
        'search': search,
        'selected_status': status,
        'selected_category': category,
        'categories': ProjectCategory.objects.all(),
    }

    return render(
        request,
        'projects/project_list.html',
        context
    )


# @user_passes_test(
#     is_superuser,
#     login_url='superuser_login'
# )
# def project_create(request):

#     project = Project()

#     if request.method == 'POST':

#         project_form = ProjectForm(
#             request.POST,
#             request.FILES,
#             instance=project
#         )

#         narrative_formset = NarrativeFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='narratives'
#         )

#         structural_formset = StructuralImageFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='structural'
#         )

#         gallery_formset = ProjectImageFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='gallery'
#         )

#         feature_form = ProjectFeaturesForm(
#             request.POST,
#             prefix='project_features'
#         )

#         feature_items_formset = ProjectFeatureItemFormSet(
#             request.POST if request.method == 'POST' else None,
#             request.FILES if request.method == 'POST' else None,
#             instance=ProjectFeatures(),
#             prefix='feature_items'
#         )
#         # Feature items are validated after the ProjectFeatures
#         # parent has been created within the transaction.

#         if (
#             project_form.is_valid()
#             and narrative_formset.is_valid()
#             and structural_formset.is_valid()
#             and gallery_formset.is_valid()
#             and feature_form.is_valid()
#             and feature_items_formset.is_valid()
#         ):

#             try:

#                 with transaction.atomic():

#                     project = project_form.save()

#                     narrative_formset.instance = project

#                     for form in narrative_formset.forms:

#                         if form.cleaned_data.get('DELETE'):
#                             continue

#                         if not form.cleaned_data or not form.has_changed():
#                             continue

#                         narrative = form.save(commit=False)
#                         narrative.project = project
#                         narrative.save()

#                         save_nested_features(
#                             narrative,
#                             form.cleaned_data.get('features_json', []),
#                             StructuralNarrativeFeature,
#                             'narrative'
#                         )

#                     narrative_formset.save_m2m()

#                     structural_formset.instance = project

#                     for form in structural_formset.forms:

#                         if form.cleaned_data.get('DELETE'):
#                             continue

#                         if not form.cleaned_data or not form.has_changed():
#                             continue

#                         structural_image = form.save(commit=False)
#                         structural_image.project = project
#                         structural_image.save()

#                         save_nested_features(
#                             structural_image,
#                             form.cleaned_data.get('features_json', []),
#                             StructuralImageFeature,
#                             'structural_image'
#                         )

#                     gallery_formset.instance = project
#                     gallery_formset.save()

#                     if feature_form.has_changed():

#                         project_features = feature_form.save(
#                             commit=False
#                         )

#                         project_features.project = project
#                         project_features.save()
#                         feature_items_formset.instance = project_features

#                         feature_items_formset.save()
#                     elif any(
#                         form.has_changed()
#                         and not form.cleaned_data.get('DELETE', False)
#                         for form in feature_items_formset.forms
#                     ):

#                         raise ValueError(
#                             'Please add the project features title and description first.'
#                         )

#                         item_formset = ProjectFeatureItemFormSet(
#                             request.POST,
#                             request.FILES,
#                             instance=project_features,
#                             prefix='feature_items'
#                         )

#                         if not item_formset.is_valid():

#                             raise ValueError(
#                                 'Please correct the project feature item errors.'
#                             )

#                         item_formset.save()

#                 messages.success(
#                     request,
#                     'Project created successfully.'
#                 )

#                 return redirect(
#                     'project_detail',
#                     project_id=project.id
#                 )

#             except Exception as error:

#                 messages.error(
#                     request,
#                     str(error)
#                 )

#         else:

#             messages.error(
#                 request,
#                 'Please correct the errors in the project form.'
#             )

#     else:

#         project_form = ProjectForm(instance=project)

#         narrative_formset = NarrativeFormSet(
#             instance=project,
#             prefix='narratives'
#         )

#         structural_formset = StructuralImageFormSet(
#             instance=project,
#             prefix='structural'
#         )

#         gallery_formset = ProjectImageFormSet(
#             instance=project,
#             prefix='gallery'
#         )

#         feature_form = ProjectFeaturesForm(
#             prefix='project_features'
#         )

#     context = {
#         'page_title': 'Add Project',
#         'project_form': project_form,
#         'narrative_formset': narrative_formset,
#         'structural_formset': structural_formset,
#         'gallery_formset': gallery_formset,
#         'feature_form': feature_form,
#         'feature_items_formset': feature_items_formset,
#         'is_edit': False,
#     }

#     return render(
#         request,
#         'admin_panel/projects/project_form.html',
#         context
#     )


# @user_passes_test(
#     is_superuser,
#     login_url='superuser_login'
# )
# def project_create(request):

#     project = Project()

#     if request.method == 'POST':

#         project_form = ProjectForm(
#             request.POST,
#             request.FILES,
#             instance=project
#         )

#         narrative_formset = NarrativeFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='narratives'
#         )

#         structural_formset = StructuralImageFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='structural'
#         )

#         gallery_formset = ProjectImageFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='gallery'
#         )

#         feature_form = ProjectFeaturesForm(
#             request.POST,
#             prefix='project_features'
#         )

#         feature_items_formset = ProjectFeatureItemFormSet(
#             request.POST,
#             request.FILES,
#             instance=ProjectFeatures(),
#             prefix='feature_items'
#         )

#         # Validate every form and formset independently.
#         project_valid = project_form.is_valid()

#         narrative_valid = narrative_formset.is_valid()

#         structural_valid = structural_formset.is_valid()

#         gallery_valid = gallery_formset.is_valid()

#         feature_valid = feature_form.is_valid()

#         feature_items_valid = feature_items_formset.is_valid()

#         # Check whether feature items were entered without
#         # providing the ProjectFeatures parent information.
#         has_feature_items = any(
#             form.has_changed()
#             and not form.cleaned_data.get('DELETE', False)
#             for form in feature_items_formset.forms
#             if hasattr(form, 'cleaned_data')
#         )

#         if (
#             has_feature_items
#             and not feature_form.has_changed()
#         ):

#             feature_form.add_error(
#                 None,
#                 'Please add the project features title and description first.'
#             )

#             feature_valid = False

#         forms_valid = all([
#             project_valid,
#             narrative_valid,
#             structural_valid,
#             gallery_valid,
#             feature_valid,
#             feature_items_valid
#         ])

#         if forms_valid:

#             try:

#                 with transaction.atomic():

#                     # Save main project.
#                     project = project_form.save()

#                     # ----------------------------------
#                     # Save structural narratives
#                     # ----------------------------------

#                     narrative_formset.instance = project

#                     for form in narrative_formset.forms:

#                         if form.cleaned_data.get('DELETE'):
#                             continue

#                         if (
#                             not form.cleaned_data
#                             or not form.has_changed()
#                         ):
#                             continue

#                         narrative = form.save(commit=False)

#                         narrative.project = project

#                         narrative.save()

#                         save_nested_features(
#                             narrative,
#                             form.cleaned_data.get(
#                                 'features_json',
#                                 []
#                             ),
#                             StructuralNarrativeFeature,
#                             'narrative'
#                         )

#                     # ----------------------------------
#                     # Save structural images
#                     # ----------------------------------

#                     structural_formset.instance = project

#                     for form in structural_formset.forms:

#                         if form.cleaned_data.get('DELETE'):
#                             continue

#                         if (
#                             not form.cleaned_data
#                             or not form.has_changed()
#                         ):
#                             continue

#                         structural_image = form.save(
#                             commit=False
#                         )

#                         structural_image.project = project

#                         structural_image.save()

#                         save_nested_features(
#                             structural_image,
#                             form.cleaned_data.get(
#                                 'features_json',
#                                 []
#                             ),
#                             StructuralImageFeature,
#                             'structural_image'
#                         )

#                     # ----------------------------------
#                     # Save project gallery images
#                     # ----------------------------------

#                     gallery_formset.instance = project

#                     gallery_formset.save()

#                     # ----------------------------------
#                     # Save project features and items
#                     # ----------------------------------

#                     if feature_form.has_changed():

#                         project_features = feature_form.save(
#                             commit=False
#                         )

#                         project_features.project = project

#                         project_features.save()

#                         # Assign the saved parent to the
#                         # already validated inline formset.
#                         feature_items_formset.instance = (
#                             project_features
#                         )

#                         feature_items_formset.save()

#                 messages.success(
#                     request,
#                     'Project created successfully.'
#                 )

#                 return redirect(
#                     'project_detail',
#                     project_id=project.id
#                 )

#             except Exception as error:

#                 messages.error(
#                     request,
#                     str(error)
#                 )

#         else:

#             messages.error(
#                 request,
#                 'Please correct the errors in the project form.'
#             )

#     else:

#         # ----------------------------------
#         # Initialize empty forms for GET
#         # ----------------------------------

#         project_form = ProjectForm(
#             instance=project
#         )

#         narrative_formset = NarrativeFormSet(
#             instance=project,
#             prefix='narratives'
#         )

#         structural_formset = StructuralImageFormSet(
#             instance=project,
#             prefix='structural'
#         )

#         gallery_formset = ProjectImageFormSet(
#             instance=project,
#             prefix='gallery'
#         )

#         feature_form = ProjectFeaturesForm(
#             prefix='project_features'
#         )

#         feature_items_formset = ProjectFeatureItemFormSet(
#             instance=ProjectFeatures(),
#             prefix='feature_items'
#         )

#     # ----------------------------------
#     # Template context
#     # ----------------------------------

#     context = {
#         'page_title': 'Add Project',

#         'project_form': project_form,

#         'narrative_formset': narrative_formset,

#         'structural_formset': structural_formset,

#         'gallery_formset': gallery_formset,

#         'feature_form': feature_form,

#         'feature_items_formset': feature_items_formset,

#         'is_edit': False,
#     }

#     return render(
#         request,
#         'projects/project_form.html',
#         context
#     )


# @user_passes_test(
#     is_superuser,
#     login_url='superuser_login'
# )
# def project_detail(request, project_id):

#     project = get_object_or_404(
#         Project.objects.select_related(
#             'category'
#         ).prefetch_related(
#             'structural_narratives__features',
#             'structural_images__features',
#             'images',
#             'project_features__features',
#         ),
#         id=project_id
#     )

#     return render(
#         request,
#         'admin_panel/projects/project_detail.html',
#         {
#             'project': project,
#         }
#     )


# @user_passes_test(
#     is_superuser,
#     login_url='superuser_login'
# )
# def project_edit(request, project_id):

#     project = get_object_or_404(
#         Project,
#         id=project_id
#     )

#     if request.method == 'POST':

#         project_form = ProjectForm(
#             request.POST,
#             request.FILES,
#             instance=project
#         )

#         narrative_formset = NarrativeFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='narratives'
#         )

#         structural_formset = StructuralImageFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='structural'
#         )

#         gallery_formset = ProjectImageFormSet(
#             request.POST,
#             request.FILES,
#             instance=project,
#             prefix='gallery'
#         )

#         feature_instance = getattr(
#             project,
#             'project_features',
#             None
#         )

#         feature_form = ProjectFeaturesForm(
#             request.POST,
#             instance=feature_instance,
#             prefix='project_features'
#         )

#         feature_items_formset = ProjectFeatureItemFormSet(
#             request.POST if request.method == 'POST' else None,
#             request.FILES if request.method == 'POST' else None,
#             instance=feature_instance or ProjectFeatures(),
#             prefix='feature_items'
#         )

#         forms_valid = (
#             project_form.is_valid()
#             and narrative_formset.is_valid()
#             and structural_formset.is_valid()
#             and gallery_formset.is_valid()
#             and feature_form.is_valid()
#             and feature_items_formset.is_valid()
#         )

#         if forms_valid:

#             try:

#                 with transaction.atomic():

#                     project_form.save()

#                     for form in narrative_formset.forms:

#                         if not form.cleaned_data:
#                             continue

#                         if form.cleaned_data.get('DELETE'):
#                             if form.instance.pk:
#                                 form.instance.delete()
#                             continue

#                         if not form.has_changed():
#                             continue

#                         narrative = form.save(commit=False)
#                         narrative.project = project
#                         narrative.save()

#                         save_nested_features(
#                             narrative,
#                             form.cleaned_data.get('features_json', []),
#                             StructuralNarrativeFeature,
#                             'narrative'
#                         )

#                     for form in structural_formset.forms:

#                         if not form.cleaned_data:
#                             continue

#                         if form.cleaned_data.get('DELETE'):
#                             if form.instance.pk:
#                                 form.instance.delete()
#                             continue

#                         if not form.has_changed():
#                             continue

#                         structural_image = form.save(commit=False)
#                         structural_image.project = project
#                         structural_image.save()

#                         save_nested_features(
#                             structural_image,
#                             form.cleaned_data.get('features_json', []),
#                             StructuralImageFeature,
#                             'structural_image'
#                         )

#                     gallery_formset.save()

#                     if feature_form.has_changed():

#                         if (
#                             not feature_form.cleaned_data.get('title')
#                             or not feature_form.cleaned_data.get('description')
#                         ):

#                             raise ValueError(
#                                 'Project features title and description are required.'
#                             )

#                         project_features = feature_form.save(
#                             commit=False
#                         )

#                         project_features.project = project
#                         project_features.save()

#                         feature_items_formset.instance = project_features

#                         feature_items_formset.save()

#                     elif feature_instance:

#                         if (
#                             not feature_form.cleaned_data.get('title')
#                             or not feature_form.cleaned_data.get('description')
#                         ):

#                             raise ValueError(
#                                 'Project features title and description cannot be empty.'
#                             )

#                         feature_items_formset.instance = feature_instance

#                         feature_items_formset.save()

#                     elif any(
#                         form.has_changed()
#                         and not form.cleaned_data.get('DELETE', False)
#                         for form in feature_items_formset.forms
#                     ):

#                         raise ValueError(
#                             'Please add project features title and description first.'
#                         )

#                     elif feature_instance:

#                         project_features = feature_instance

#                     else:

#                         project_features = None

#                     if project_features:

#                         item_formset = ProjectFeatureItemFormSet(
#                             request.POST,
#                             request.FILES,
#                             instance=project_features,
#                             prefix='feature_items'
#                         )

#                         if not item_formset.is_valid():

#                             raise ValueError(
#                                 'Please correct the project feature item errors.'
#                             )

#                         item_formset.save()

#                 messages.success(
#                     request,
#                     'Project updated successfully.'
#                 )

#                 return redirect(
#                     'project_detail',
#                     project_id=project.id
#                 )

#             except Exception as error:

#                 messages.error(request, str(error))

#         else:

#             messages.error(
#                 request,
#                 'Please correct the errors in the form.'
#             )

#     else:

#         project_form = ProjectForm(instance=project)

#         narrative_formset = NarrativeFormSet(
#             instance=project,
#             prefix='narratives'
#         )

#         structural_formset = StructuralImageFormSet(
#             instance=project,
#             prefix='structural'
#         )

#         gallery_formset = ProjectImageFormSet(
#             instance=project,
#             prefix='gallery'
#         )

#         feature_instance = getattr(
#             project,
#             'project_features',
#             None
#         )

#         feature_form = ProjectFeaturesForm(
#             instance=feature_instance,
#             prefix='project_features'
#         )

#     context = {
#         'page_title': 'Edit Project',
#         'project_form': project_form,
#         'narrative_formset': narrative_formset,
#         'structural_formset': structural_formset,
#         'gallery_formset': gallery_formset,
#         'feature_form': feature_form,
#         'feature_items_formset': feature_items_formset,
#         'is_edit': True,
#         'project': project,
#     }

#     return render(
#         request,
#         'admin_panel/projects/project_form.html',
#         context
#     )

# @user_passes_test(
#     is_superuser,
#     login_url='superuser_login'
# )
# @require_POST
# def project_delete(request, project_id):

#     project = get_object_or_404(
#         Project,
#         id=project_id
#     )

#     project.delete()

#     messages.success(
#         request,
#         'Project deleted successfully.'
#     )

#     return redirect('project_list')


@user_passes_test(
    is_superuser,
    login_url='superuser_login'
)
def project_category_list(request):

    categories = ProjectCategory.objects.annotate(
        project_count=Count('projects')
    )

    form = ProjectCategoryForm()

    if request.method == 'POST':

        form = ProjectCategoryForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Project category created successfully.'
            )

            return redirect('project_categories')

    return render(
        request,
        'categories/category_list.html',
        {
            'categories': categories,
            'form': form,
        }
    )

@user_passes_test(
    is_superuser,
    login_url='superuser_login'
)
@require_POST
def project_category_delete(request, category_id):

    category = get_object_or_404(
        ProjectCategory,
        id=category_id
    )

    if category.projects.exists():

        messages.error(
            request,
            'This category is assigned to projects and cannot be deleted.'
        )

    else:

        category.delete()

        messages.success(
            request,
            'Category deleted successfully.'
        )

    return redirect('project_categories')


from itertools import zip_longest

from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    ProjectForm,
    ProjectFeaturesForm,
    NarrativeFormSet,
    StructuralImageFormSet,
    ProjectImageFormSet,
    ProjectFeatureItemFormSet,
)
from .models import (
    Project,
    ProjectFeatures,
    StructuralNarrativeFeature,
    StructuralImageFeature,
)


def is_superuser(user):
    return user.is_active and user.is_superuser


# ======================================================================
# Feature rows (Name / Value) helpers
# ======================================================================

def prepare_features(formset):
    """
    Attach to every form in the formset:
        form.feature_rows   -> rows to render [{'name':..., 'value':...}]
        form.feature_errors -> validation messages
        form.feature_clean  -> validated rows ready to save
    Returns False if any (non-deleted) card has invalid feature rows.
    """
    all_ok = True

    for form in formset.forms:
        form.feature_rows = []
        form.feature_errors = []
        form.feature_clean = []

        if formset.is_bound:
            names = formset.data.getlist(f'{form.prefix}-feature-name')
            values = formset.data.getlist(f'{form.prefix}-feature-value')

            for name, value in zip_longest(names, values, fillvalue=''):
                name = (name or '').strip()
                value = (value or '').strip()

                if not name and not value:
                    continue

                form.feature_rows.append({'name': name, 'value': value})

                message = None
                if not name or not value:
                    message = 'Every feature needs both a name and a value.'
                elif len(name) > 255 or len(value) > 255:
                    message = 'Feature name and value must not exceed 255 characters.'

                if message:
                    if message not in form.feature_errors:
                        form.feature_errors.append(message)
                else:
                    form.feature_clean.append({'name': name, 'value': value})

            deleted = getattr(form, 'cleaned_data', {}).get('DELETE', False)
            if form.feature_errors and not deleted:
                all_ok = False

        elif not form.instance._state.adding:
            form.feature_rows = list(form.instance.features.values('name', 'value'))

    return all_ok


def save_formset_with_features(formset, project, FeatureModel, fk_name):
    """Save each card (create / update / delete) and replace its features."""
    for form in formset.forms:
        cleaned = getattr(form, 'cleaned_data', None)

        if not cleaned:
            continue

        if cleaned.get('DELETE'):
            if not form.instance._state.adding:
                form.instance.delete()
            continue

        if form.instance._state.adding and not form.has_changed():
            continue

        obj = form.save(commit=False)
        obj.project = project
        obj.save()
        form.save_m2m()

        FeatureModel.objects.filter(**{fk_name: obj}).delete()
        FeatureModel.objects.bulk_create([
            FeatureModel(**{fk_name: obj}, name=row['name'], value=row['value'])
            for row in form.feature_clean
        ])


# ======================================================================
# Create + Edit (one shared view)
# ======================================================================

@user_passes_test(is_superuser, login_url='superuser_login')
def project_save(request, project_id=None):

    is_edit = project_id is not None
    project = get_object_or_404(Project, id=project_id) if is_edit else Project()

    features_obj = (
        ProjectFeatures.objects.filter(project=project).first() if is_edit else None
    )

    is_post = request.method == 'POST'
    data = request.POST if is_post else None
    files = request.FILES if is_post else None

    project_form = ProjectForm(data, files, instance=project)

    narrative_formset = NarrativeFormSet(
        data, files, instance=project, prefix='narratives'
    )
    structural_formset = StructuralImageFormSet(
        data, files, instance=project, prefix='structural'
    )
    gallery_formset = ProjectImageFormSet(
        data, files, instance=project, prefix='gallery'
    )
    feature_form = ProjectFeaturesForm(
        data, files, instance=features_obj, prefix='project_features'
    )
    feature_items_formset = ProjectFeatureItemFormSet(
        data, files, instance=features_obj or ProjectFeatures(), prefix='feature_items'
    )

    if is_post:

        project_valid = project_form.is_valid()
        narrative_valid = narrative_formset.is_valid()
        structural_valid = structural_formset.is_valid()
        gallery_valid = gallery_formset.is_valid()
        feature_valid = feature_form.is_valid()
        feature_items_valid = feature_items_formset.is_valid()

        # Validate the Name/Value feature rows (both calls always run)
        narrative_features_ok = prepare_features(narrative_formset)
        structural_features_ok = prepare_features(structural_formset)

        # Feature items need their parent title + description
        has_feature_items = any(
            form.has_changed() and not form.cleaned_data.get('DELETE', False)
            for form in feature_items_formset.forms
            if hasattr(form, 'cleaned_data')
        )

        if has_feature_items and not features_obj and not feature_form.has_changed():
            feature_form.add_error(
                None,
                'Please add the project features title and description first.'
            )
            feature_valid = False

        if all([
            project_valid, narrative_valid, structural_valid, gallery_valid,
            feature_valid, feature_items_valid,
            narrative_features_ok, structural_features_ok,
        ]):
            try:
                with transaction.atomic():

                    saved_project = project_form.save()

                    save_formset_with_features(
                        narrative_formset, saved_project,
                        StructuralNarrativeFeature, 'narrative',
                    )

                    save_formset_with_features(
                        structural_formset, saved_project,
                        StructuralImageFeature, 'structural_image',
                    )

                    gallery_formset.instance = saved_project
                    gallery_formset.save()

                    if feature_form.has_changed() or features_obj:
                        saved_features = feature_form.save(commit=False)
                        saved_features.project = saved_project
                        saved_features.save()

                        feature_items_formset.instance = saved_features
                        feature_items_formset.save()

                messages.success(
                    request,
                    'Project updated successfully.' if is_edit
                    else 'Project created successfully.'
                )
                return redirect('project_detail', project_id=saved_project.id)

            except Exception as error:
                messages.error(request, str(error))

        else:
            messages.error(request, 'Please correct the errors in the project form.')

    else:
        prepare_features(narrative_formset)
        prepare_features(structural_formset)

    return render(request, 'projects/project_form.html', {
        'page_title': 'Edit Project' if is_edit else 'Add Project',
        'is_edit': is_edit,
        'project': project,
        'project_form': project_form,
        'narrative_formset': narrative_formset,
        'structural_formset': structural_formset,
        'gallery_formset': gallery_formset,
        'feature_form': feature_form,
        'feature_items_formset': feature_items_formset,
    })


@user_passes_test(is_superuser, login_url='superuser_login')
def project_create(request):
    return project_save(request)


@user_passes_test(is_superuser, login_url='superuser_login')
def project_edit(request, project_id):
    return project_save(request, project_id)


# ======================================================================
# Detail + Delete
# ======================================================================

@user_passes_test(is_superuser, login_url='superuser_login')
def project_detail(request, project_id):

    project = get_object_or_404(
        Project.objects.select_related('category').prefetch_related(
            'structural_narratives__features',
            'structural_images__features',
            'images',
            'project_features__features',
        ),
        id=project_id
    )

    return render(request, 'projects/project_detail.html', {
        'project': project,
    })


@user_passes_test(is_superuser, login_url='superuser_login')
@require_POST
def project_delete(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    project.delete()
    messages.success(request, 'Project deleted successfully.')
    return redirect('project_list')