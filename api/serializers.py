
from rest_framework import serializers

from admin_panel.models import *


class EnquirySerializer(serializers.ModelSerializer):

    class Meta:

        model = Enquiry

        fields = [
            'id',
            'full_name',
            'email',
            'project_type',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
        ]

    def validate_full_name(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                'Please enter your full name.'
            )

        return value

    def validate_email(self, value):

        value = value.strip().lower()

        if not value:
            raise serializers.ValidationError(
                'Please enter your email address.'
            )

        return value

from rest_framework import serializers
from admin_panel.models import ContactProjectType


class ContactProjectTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = ContactProjectType

        fields = [
            'id',
            'name',
        ]

class ContactSerializer(serializers.ModelSerializer):

    class Meta:

        model = Contact

        fields = [
            'id',
            'full_name',
            'email',
            'project_location',
            'project_type',
            'estimated_budget',
            'project_brief',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
        ]

    def validate_full_name(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                'Please enter your full name.'
            )

        return value

    def validate_email(self, value):

        value = value.strip().lower()

        if not value:
            raise serializers.ValidationError(
                'Please enter your email address.'
            )

        return value

    def validate_project_location(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                'Please enter your project location.'
            )

        return value

    def validate_project_brief(self, value):

        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                'Please enter your project brief.'
            )

        return value

    def validate_estimated_budget(self, value):

        valid_choices = dict(Contact.BUDGET_CHOICES)

        if value not in valid_choices:
            raise serializers.ValidationError(
                'Please select a valid budget range.'
            )

        return value

from rest_framework import serializers
from admin_panel.models import EmailSubscription


class EmailSubscriptionSerializer(serializers.ModelSerializer):

    class Meta:

        model = EmailSubscription

        fields = [
            'id',
            'email',
            'is_active',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'is_active',
            'created_at',
        ]

    def validate_email(self, value):

        value = value.strip().lower()

        if not value:
            raise serializers.ValidationError(
                'Please enter your email address.'
            )

        if EmailSubscription.objects.filter(
            email__iexact=value
        ).exists():

            raise serializers.ValidationError(
                'This email is already subscribed.'
            )

        return value

class SelectedProjectSerializer(serializers.ModelSerializer):

    main_image = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            'id',
            'main_image',
            'subcategory_name',
            'city',
            'title',
        ]

    def get_main_image(self, obj):

        request = self.context.get('request')

        if obj.main_image:
            image_url = obj.main_image.url

            if request:
                return request.build_absolute_uri(image_url)

            return image_url

        return None

class ProjectCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = ProjectCategory
        fields = [
            'id',
            'name',
        ]


class FeaturedProjectSerializer(serializers.ModelSerializer):

    main_image = serializers.SerializerMethodField()

    class Meta:
        model = Project

        fields = [
            'id',
            'main_image',
            'city',
            'subcategory_name',
            'featured',
            'title',
            'description',
            'build_area',
            'status',
            'year_of_completion',
        ]

    def get_main_image(self, obj):

        if obj.main_image:

            request = self.context.get('request')

            image_url = obj.main_image.url

            if request:
                return request.build_absolute_uri(image_url)

            return image_url

        return None

class AllProjectsSerializer(serializers.ModelSerializer):

    category = serializers.CharField(
        source='category.name',
        read_only=True
    )

    main_image = serializers.SerializerMethodField()

    class Meta:
        model = Project

        fields = [
            'id',
            'city',
            'category',
            'subcategory_name',
            'main_image',
            'title',
            'status',
        ]

    def get_main_image(self, obj):

        if obj.main_image:

            request = self.context.get('request')
            image_url = obj.main_image.url

            if request:
                return request.build_absolute_uri(image_url)

            return image_url

        return None
