from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from admin_panel.models import *
from .serializers import *
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from .serializers import SelectedProjectSerializer
from django.db.models import Count, Q
from .utils import *

@api_view(['POST'])
def create_enquiry_api(request):

    serializer = EnquirySerializer(data=request.data)

    if serializer.is_valid():

        enquiry = serializer.save()
        send_enquiry_notification(enquiry)

        return Response({
            'status': True,
            'message': 'Your enquiry has been submitted successfully.',
            'data': EnquirySerializer(enquiry).data
        }, status=status.HTTP_201_CREATED)

    return Response({
        'status': False,
        'message': 'Please correct the errors.',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET'])
def contact_budget_choices_api(request):

    budget_choices = [
        {
            'value': value,
            'label': label
        }
        for value, label in Contact.BUDGET_CHOICES
    ]

    return Response(
        {
            'status': True,
            'message': 'Budget choices retrieved successfully.',
            'data': budget_choices
        },
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
def contact_project_types_api(request):

    project_types = ContactProjectType.objects.all()

    serializer = ContactProjectTypeSerializer(
        project_types,
        many=True
    )

    return Response({

        'status': True,

        'message': 'Contact project types retrieved successfully.',

        'data': serializer.data

    }, status=status.HTTP_200_OK)

@api_view(['POST'])
def create_contact_api(request):

    serializer = ContactSerializer(data=request.data)

    if serializer.is_valid():

        contact = serializer.save()
        send_contact_notification(contact)

        return Response({

            'status': True,

            'message': 'Your contact enquiry has been submitted successfully.',

            'data': ContactSerializer(contact).data

        }, status=status.HTTP_201_CREATED)

    return Response({

        'status': False,

        'message': 'Please correct the errors.',

        'errors': serializer.errors

    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_email_subscription_api(request):

    serializer = EmailSubscriptionSerializer(
        data=request.data
    )

    if serializer.is_valid():

        subscription = serializer.save()

        return Response({

            'status': True,

            'message': 'Thank you for subscribing to our newsletter!',

            'data': EmailSubscriptionSerializer(subscription).data

        }, status=status.HTTP_201_CREATED)

    return Response({

        'status': False,

        'message': 'Please correct the errors.',

        'errors': serializer.errors

    }, status=status.HTTP_400_BAD_REQUEST)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from admin_panel.models import Project
from .serializers import SelectedProjectSerializer
class SelectedProjectsAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        selected_projects = Project.objects.filter(
            selected_project=True
        ).select_related(
            'category'
        ).order_by(
            '-created_at'
        )

        serializer = SelectedProjectSerializer(
            selected_projects,
            many=True,
            context={'request': request}
        )

        return Response(
            {
                'status': True,
                'message': 'Selected projects retrieved successfully.',
                'count': selected_projects.count(),
                'data': serializer.data
            },
            status=status.HTTP_200_OK
        )

class ProjectCategoriesAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        categories = ProjectCategory.objects.all().order_by('name')

        serializer = ProjectCategorySerializer(
            categories,
            many=True
        )

        return Response(
            {
                'status': True,
                'message': 'Project categories retrieved successfully.',
                'count': len(serializer.data),
                'data': serializer.data
            },
            status=status.HTTP_200_OK
        )

class FeaturedProjectsAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        featured_projects = Project.objects.filter(
            featured=True
        ).order_by(
            '-created_at'
        )

        serializer = FeaturedProjectSerializer(
            featured_projects,
            many=True,
            context={'request': request}
        )

        return Response(
            {
                'status': True,
                'message': 'Featured projects retrieved successfully.',
                'count': len(serializer.data),
                'data': serializer.data
            },
            status=status.HTTP_200_OK
        )



class AllProjectsAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        # Get selected category from query parameters
        category_name = request.query_params.get(
            'selected_category', ''
        ).strip()

        projects = Project.objects.select_related(
            'category'
        ).all()

        # Filter by category
        if category_name and category_name.lower() != 'all works':

            projects = projects.filter(
                category__name__iexact=category_name
            )

        projects = projects.order_by('-created_at')

        serializer = AllProjectsSerializer(
            projects,
            many=True,
            context={'request': request}
        )

        return Response(
            {
                'status': True,
                'message': 'Projects retrieved successfully.',
                'selected_category': category_name or 'All Works',
                'count': len(serializer.data),
                'data': serializer.data
            },
            status=status.HTTP_200_OK
        )


class ProjectDetailAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, project_id):

        project = get_object_or_404(
            Project.objects.select_related(
                'category',
                'project_features'
            ).prefetch_related(
                'structural_narratives__features',
                'structural_images__features',
                'project_features__features',
                'images',
            ),
            id=project_id
        )

        serializer = ProjectDetailSerializer(
            project,
            context={'request': request}
        )

        return Response(
            {
                'status': True,
                'message': 'Project details retrieved successfully.',
                'data': serializer.data
            },
            status=status.HTTP_200_OK
        )


class CategoryProjectStatisticsAPIView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        # ==========================================
        # 1. Overall Project Statistics
        # ==========================================

        overall_statistics = Project.objects.aggregate(

            total_projects=Count('id'),

            ongoing_projects=Count(
                'id',
                filter=Q(status='inprogress')
            ),

            completed_projects=Count(
                'id',
                filter=Q(status='completed')
            )

        )

        # ==========================================
        # 2. Category-wise Project Counts
        # ==========================================

        categories = (
            ProjectCategory.objects
            .annotate(

                total_projects=Count(
                    'projects',
                    distinct=True
                ),

                ongoing_projects=Count(
                    'projects',
                    filter=Q(
                        projects__status='inprogress'
                    ),
                    distinct=True
                ),

                completed_projects=Count(
                    'projects',
                    filter=Q(
                        projects__status='completed'
                    ),
                    distinct=True
                )

            )
            .order_by('name')
        )

        # ==========================================
        # 3. Most Used Subcategory Under Each Category
        # ==========================================

        subcategory_statistics = (
            Project.objects
            .exclude(
                subcategory_name__isnull=True
            )
            .exclude(
                subcategory_name__exact=''
            )
            .values(
                'category_id',
                'subcategory_name'
            )
            .annotate(
                usage_count=Count('id')
            )
            .order_by(
                'category_id',
                '-usage_count',
                'subcategory_name'
            )
        )

        # Store the most-used subcategory for each category
        most_used_subcategories = {}

        for item in subcategory_statistics:

            category_id = item['category_id']

            if category_id not in most_used_subcategories:

                most_used_subcategories[category_id] = {
                    'name': item['subcategory_name'],
                    'usage_count': item['usage_count']
                }

        # ==========================================
        # 4. Prepare Category Response
        # ==========================================

        category_data = []

        for category in categories:

            subcategory = most_used_subcategories.get(
                category.pk
            )

            category_image = None

            if category.image:
                category_image = request.build_absolute_uri(
                    category.image.url
                )

            category_data.append({

                'category_id': category.pk,

                'category_name': category.name,
                'category_image': category_image,

                'most_used_subcategory': (
                    subcategory['name']
                    if subcategory else None
                ),

                'subcategory_usage_count': (
                    subcategory['usage_count']
                    if subcategory else 0
                ),

                'ongoing_projects': category.ongoing_projects,

                'completed_projects': category.completed_projects,

                'total_projects': category.total_projects

            })

        # ==========================================
        # 5. Final API Response
        # ==========================================

        return Response({

            'overall_statistics': overall_statistics,

            'category_statistics': category_data

        })