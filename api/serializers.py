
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



# =========================================================
# IMAGE URL HELPER
# =========================================================

def get_image_url(obj, field_name, context):

    image = getattr(obj, field_name, None)

    if not image:
        return None

    try:
        image_url = image.url
    except (ValueError, AttributeError):
        return None

    request = context.get('request')

    if request:
        return request.build_absolute_uri(image_url)

    return image_url


# =========================================================
# BASIC PROJECT DETAILS
# =========================================================

class ProjectBasicDetailsSerializer(serializers.ModelSerializer):

    plot_area = serializers.CharField(
        source='land_area',
        read_only=True
    )

    build_up_area = serializers.CharField(
        source='build_area',
        read_only=True
    )

    main_image = serializers.SerializerMethodField()

    category = serializers.CharField(
        source='category.name',
        read_only=True
    )

    class Meta:
        model = Project

        fields = [
            'id',
            'category',
            'subcategory_name',
            'city',
            'title',
            'description',
            'plot_area',
            'build_up_area',
            'structural_system',
            'status',
            'year_of_completion',
            'main_image',
        ]

    def get_main_image(self, obj):
        return get_image_url(
            obj,
            'main_image',
            self.context
        )


# =========================================================
# STRUCTURAL NARRATIVE FEATURES
# =========================================================

class StructuralNarrativeFeatureSerializer(serializers.ModelSerializer):

    class Meta:
        model = StructuralNarrativeFeature

        fields = [
            'name',
            'value',
        ]


# =========================================================
# STRUCTURAL NARRATIVE
# =========================================================

class ProjectStructuralNarrativeSerializer(serializers.ModelSerializer):

    features = StructuralNarrativeFeatureSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = ProjectStructuralNarrative

        fields = [
            'title',
            'description',
            'features',
        ]


# =========================================================
# STRUCTURAL IMAGE FEATURES
# =========================================================

class StructuralImageFeatureSerializer(serializers.ModelSerializer):

    class Meta:
        model = StructuralImageFeature

        fields = [
            'name',
            'value',
        ]


# =========================================================
# STRUCTURAL IMAGES
# =========================================================

class ProjectStructuralImageSerializer(serializers.ModelSerializer):

    image = serializers.SerializerMethodField()

    # Model has subtitle, so expose it as description.
    description = serializers.CharField(
        source='subtitle',
        read_only=True
    )

    features = StructuralImageFeatureSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = ProjectStructuralImage

        fields = [
            'title',
            'description',
            'image',
            'features',
        ]

    def get_image(self, obj):
        return get_image_url(
            obj,
            'image',
            self.context
        )


# =========================================================
# MATERIALITY ENGINEERING FEATURE ITEMS
# =========================================================

class ProjectFeatureItemSerializer(serializers.ModelSerializer):

    image = serializers.SerializerMethodField()

    class Meta:
        model = ProjectFeatureItem

        fields = [
            'image',
            'name',
            'description',
        ]

    def get_image(self, obj):
        return get_image_url(
            obj,
            'image',
            self.context
        )


# =========================================================
# MATERIALITY ENGINEERING
# =========================================================

class ProjectFeaturesSerializer(serializers.ModelSerializer):

    features = ProjectFeatureItemSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = ProjectFeatures

        fields = [
            'title',
            'description',
            'features',
        ]


# =========================================================
# PROJECT GALLERY IMAGES
# =========================================================

class ProjectGalleryImageSerializer(serializers.ModelSerializer):

    image = serializers.SerializerMethodField()

    class Meta:
        model = ProjectImage

        fields = [
            'title',
            'description',
            'image',
        ]

    def get_image(self, obj):
        return get_image_url(
            obj,
            'image',
            self.context
        )


# =========================================================
# COMPLETE PROJECT DETAIL SERIALIZER
# =========================================================

class ProjectDetailSerializer(serializers.ModelSerializer):

    basic_details = serializers.SerializerMethodField()

    structural_narrative = ProjectStructuralNarrativeSerializer(
        source='structural_narratives',
        many=True,
        read_only=True
    )

    structural_images = ProjectStructuralImageSerializer(
        many=True,
        read_only=True
    )

    materiality_engineering = serializers.SerializerMethodField()

    gallery = serializers.SerializerMethodField()

    class Meta:
        model = Project

        fields = [
            'basic_details',
            'structural_narrative',
            'structural_images',
            'materiality_engineering',
            'gallery',
        ]

    def get_basic_details(self, obj):

        return ProjectBasicDetailsSerializer(
            obj,
            context=self.context
        ).data

    def get_materiality_engineering(self, obj):

        try:
            project_features = obj.project_features
        except ProjectFeatures.DoesNotExist:
            return None

        return ProjectFeaturesSerializer(
            project_features,
            context=self.context
        ).data

    def get_gallery(self, obj):

        gallery_images = ProjectGalleryImageSerializer(
            obj.images.all(),
            many=True,
            context=self.context
        ).data

        return {
            'gallery_title': obj.gallery_title,
            'images': gallery_images
        }

