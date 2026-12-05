
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from admin_panel.models import *
from .serializers import *


@api_view(['POST'])
def create_enquiry_api(request):

    serializer = EnquirySerializer(data=request.data)

    if serializer.is_valid():

        enquiry = serializer.save()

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