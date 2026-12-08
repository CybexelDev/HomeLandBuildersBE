from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
import re
import uuid
import os
from django.core.files.uploadedfile import UploadedFile
from django.utils.deconstruct import deconstructible
from django.core.validators import (
    FileExtensionValidator,
    MinValueValidator
)

def validate_contact_name(value):

    value = value.strip()

    if len(value) < 3:
        raise ValidationError(
            "Full name must contain at least 3 characters."
        )

    if not all(
        char.isalpha() or char.isspace()
        for char in value
    ):
        raise ValidationError(
            "Full name must contain only letters and spaces."
        )

    if not any(char.isalpha() for char in value):
        raise ValidationError(
            "Please enter a valid full name."
        )


def validate_project_location(value):

    value = value.strip()

    if len(value) < 3:
        raise ValidationError(
            "Project location must contain at least 3 characters."
        )

    if '<' in value or '>' in value:
        raise ValidationError(
            "HTML tags and scripts are not allowed in project location."
        )

    if not re.fullmatch(
        r"[\w\s,./()'-]+",
        value,
        flags=re.UNICODE
    ):
        raise ValidationError(
            "Please enter a valid project location."
        )


def validate_project_brief(value):

    value = value.strip()

    if len(value) < 20:
        raise ValidationError(
            "Project brief must contain at least 20 characters."
        )

    if len(value) > 2000:
        raise ValidationError(
            "Project brief cannot exceed 2000 characters."
        )

    if '<' in value or '>' in value:
        raise ValidationError(
            "HTML tags and scripts are not allowed in project brief."
        )

    if not any(char.isalpha() for char in value):
        raise ValidationError(
            "Project brief must contain meaningful text."
        )


def validate_full_name(value):

    value = value.strip()

    if len(value) < 3:
        raise ValidationError(
            "Full name must contain at least 3 characters."
        )

    if not all(
        char.isalpha() or char.isspace()
        for char in value
    ):
        raise ValidationError(
            "Full name must contain only letters and spaces. Numbers and special characters are not allowed."
        )

    if not any(char.isalpha() for char in value):
        raise ValidationError(
            "Full name must contain letters."
        )


def is_new_upload(value):
    """True only for a newly uploaded file, False for an already saved one."""

    return (
        isinstance(value, UploadedFile)
        or getattr(value, '_committed', None) is False
    )


@deconstructible
class NewImageExtensionValidator(FileExtensionValidator):

    def __call__(self, value):

        if is_new_upload(value):

            super().__call__(value)


def validate_image_size(value):
    return

    # if not is_new_upload(value):
    #     return

    # max_size = 5 * 1024 * 1024

    # if value.size > max_size:

    #     raise ValidationError(
    #         'Image size must not exceed 5 MB.'
    #     )


def validate_required_text(value):

    if not value or not value.strip():

        raise ValidationError(
            'This field cannot be empty or contain only spaces.'
        )


class ProjectCategory(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True,
        validators=[validate_required_text]
    )

    image = models.ImageField(
        upload_to='project_categories/',
        blank=True,
        null=True
    )


    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.name:

            self.name = self.name.strip()

            if ProjectCategory.objects.filter(
                name__iexact=self.name
            ).exclude(pk=self.pk).exists():

                raise ValidationError({
                    'name': 'This project category already exists.'
                })

    def save(self, *args, **kwargs):

        if self.name:
            self.name = self.name.strip()

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return self.name

    class Meta:

        ordering = ['name']

        verbose_name = 'Project Category'

        verbose_name_plural = 'Project Categories'


class Project(models.Model):

    PROJECT_STATUS_CHOICES = [

        ('inprogress', 'In Progress'),

        ('completed', 'Completed'),

    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    category = models.ForeignKey(
        ProjectCategory,
        on_delete=models.PROTECT,
        related_name='projects'
    )

    subcategory_name = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    title = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    description = models.TextField(
        validators=[validate_required_text]
    )

    land_area = models.CharField(
        max_length=100,
        validators=[validate_required_text]
    )

    build_area = models.CharField(
        max_length=100,
        validators=[validate_required_text]
    )

    status = models.CharField(
        max_length=20,
        choices=PROJECT_STATUS_CHOICES,
        default='inprogress'
    )

    structural_system = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    city = models.CharField(
        max_length=150,
        validators=[validate_required_text]
    )

    year_of_completion = models.PositiveIntegerField(
        blank=True,
        null=True,
        validators=[
            MinValueValidator(1)
        ]
    )

    gallery_title = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    main_image = models.ImageField(
        upload_to='homeland/projects/',
        blank=True,
        null=True,
        validators=[
            NewImageExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
            ),
            validate_image_size
        ]
    )

    featured = models.BooleanField(
        default=False
    )

    selected_project = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.title:
            self.title = self.title.strip()

        if self.city:
            self.city = self.city.strip()

        if self.subcategory_name:
            self.subcategory_name = self.subcategory_name.strip()

        if self.gallery_title:
            self.gallery_title = self.gallery_title.strip()

        if self.year_of_completion:

            from django.utils import timezone

            current_year = timezone.now().year

            if self.year_of_completion > current_year:

                raise ValidationError({
                    'year_of_completion':
                    'Year of completion cannot be in the future.'
                })

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return self.title

    class Meta:

        ordering = ['-created_at']

        verbose_name = 'Project'

        verbose_name_plural = 'Projects'


class ProjectStructuralNarrative(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='structural_narratives'
    )

    title = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    description = models.TextField(
        validators=[validate_required_text]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.title:
            self.title = self.title.strip()

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.title} - {self.project.title}"

    class Meta:

        ordering = ['created_at']

        verbose_name = 'Project Structural Narrative'

        verbose_name_plural = 'Project Structural Narratives'


class StructuralNarrativeFeature(models.Model):

    narrative = models.ForeignKey(
        ProjectStructuralNarrative,
        on_delete=models.CASCADE,
        related_name='features'
    )

    name = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    value = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.name:
            self.name = self.name.strip()

        if self.value:
            self.value = self.value.strip()

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.name}: {self.value}"

    class Meta:

        ordering = ['created_at']

        verbose_name = 'Structural Narrative Feature'

        verbose_name_plural = 'Structural Narrative Features'


class ProjectStructuralImage(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='structural_images'
    )

    title = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    subtitle = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    image = models.ImageField(
        upload_to='homeland/projects/structural_images/',
        validators=[
            NewImageExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
            ),
            validate_image_size
        ]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.title:
            self.title = self.title.strip()

        if self.subtitle:
            self.subtitle = self.subtitle.strip()

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.title} - {self.project.title}"

    class Meta:

        ordering = ['created_at']

        verbose_name = 'Project Structural Image'

        verbose_name_plural = 'Project Structural Images'


class StructuralImageFeature(models.Model):

    structural_image = models.ForeignKey(
        ProjectStructuralImage,
        on_delete=models.CASCADE,
        related_name='features'
    )

    name = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    value = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.name:
            self.name = self.name.strip()

        if self.value:
            self.value = self.value.strip()

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.name}: {self.value}"

    class Meta:

        ordering = ['created_at']

        verbose_name = 'Structural Image Feature'

        verbose_name_plural = 'Structural Image Features'


class ProjectFeatures(models.Model):

    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name='project_features'
    )

    title = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    description = models.TextField(
        validators=[validate_required_text]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.title:
            self.title = self.title.strip()

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.title} - {self.project.title}"

    class Meta:

        verbose_name = 'Project Features'

        verbose_name_plural = 'Project Features'


class ProjectFeatureItem(models.Model):

    project_feature = models.ForeignKey(
        ProjectFeatures,
        on_delete=models.CASCADE,
        related_name='features'
    )

    image = models.ImageField(
        upload_to='homeland/projects/features/',
        validators=[
            NewImageExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
            ),
            validate_image_size
        ]
    )

    name = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    description = models.TextField(
        validators=[validate_required_text]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.name:
            self.name = self.name.strip()

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return self.name

    class Meta:

        ordering = ['created_at']

        verbose_name = 'Project Feature Item'

        verbose_name_plural = 'Project Feature Items'


class ProjectImage(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='images'
    )

    title = models.CharField(
        max_length=255,
        validators=[validate_required_text]
    )

    description = models.TextField(
        blank=True
    )

    image = models.ImageField(
        upload_to='homeland/projects/gallery/',
        validators=[
            NewImageExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
            ),
            validate_image_size
        ]
    )

    display_order = models.PositiveIntegerField(
        default=0,
        validators=[
            MinValueValidator(0)
        ]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.title:
            self.title = self.title.strip()

        if self.description:
            self.description = self.description.strip()

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.title} - {self.project.title}"

    class Meta:

        ordering = ['display_order', '-created_at']

        verbose_name = 'Project Image'

        verbose_name_plural = 'Project Images'

class ContactProjectType(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True,
        validators=[validate_required_text]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.name:
            self.name = self.name.strip()

        if not self.name:
            raise ValidationError({
                'name': 'Please enter a project type.'
            })

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return self.name

    class Meta:

        ordering = ['name']

        verbose_name = 'Contact Project Type'

        verbose_name_plural = 'Contact Project Types'


class Enquiry(models.Model):

    full_name = models.CharField(
        max_length=255,
        validators=[validate_full_name]
    )

    email = models.EmailField(
        max_length=254
    )

    project_type = models.ForeignKey(
        ContactProjectType,
        on_delete=models.PROTECT,
        related_name='enquiries'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.full_name:
            self.full_name = self.full_name.strip()

        if self.email:
            self.email = self.email.strip().lower()

        if not self.project_type_id:
            raise ValidationError({
                'project_type': 'Please select a project type.'
            })

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.full_name} - {self.project_type.name}"

    class Meta:

        ordering = ['-created_at']

        verbose_name = 'Enquiry'

        verbose_name_plural = 'Enquiries'




class Contact(models.Model):

    BUDGET_CHOICES = [

        ('below_10_lakhs', 'Below ₹10 Lakhs'),

        ('10_25_lakhs', '₹10 Lakhs - ₹25 Lakhs'),

        ('25_50_lakhs', '₹25 Lakhs - ₹50 Lakhs'),

        ('50_lakhs_1_crore', '₹50 Lakhs - ₹1 Crore'),

        ('above_1_crore', 'Above ₹1 Crore'),

        ('not_decided', 'Not Yet Decided'),

    ]

    full_name = models.CharField(
        max_length=255,
        validators=[validate_contact_name]
    )

    email = models.EmailField(
        max_length=254
    )

    project_location = models.CharField(
        max_length=255,
        validators=[validate_project_location]
    )

    project_type = models.ForeignKey(
        ContactProjectType,
        on_delete=models.PROTECT,
        related_name='contacts'
    )

    estimated_budget = models.CharField(
        max_length=30,
        choices=BUDGET_CHOICES
    )

    project_brief = models.TextField(
        validators=[validate_project_brief]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.full_name:
            self.full_name = self.full_name.strip()

        if self.email:
            self.email = self.email.strip().lower()

        if self.project_location:
            self.project_location = self.project_location.strip()

        if self.project_brief:
            self.project_brief = self.project_brief.strip()

        if not self.project_type_id:
            raise ValidationError({
                'project_type': 'Please select a project type.'
            })

        if self.estimated_budget not in dict(self.BUDGET_CHOICES):
            raise ValidationError({
                'estimated_budget': 'Please select a valid budget range.'
            })

    def save(self, *args, **kwargs):

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return f"{self.full_name} - {self.project_type.name}"

    class Meta:

        ordering = ['-created_at']

        verbose_name = 'Contact Enquiry'

        verbose_name_plural = 'Contact Enquiries'



class EmailSubscription(models.Model):

    email = models.EmailField(
        unique=True,
        validators=[validate_email],
        error_messages={
            'unique': 'This email is already subscribed.'
        }
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def clean(self):

        super().clean()

        if self.email:

            self.email = self.email.strip().lower()

            if not self.email:

                raise ValidationError({
                    'email': 'Email address is required.'
                })

            validate_email(self.email)

            if EmailSubscription.objects.filter(
                email__iexact=self.email
            ).exclude(pk=self.pk).exists():

                raise ValidationError({
                    'email': 'This email is already subscribed.'
                })

    def save(self, *args, **kwargs):

        if self.email:

            self.email = self.email.strip().lower()

        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):

        return self.email

    class Meta:

        ordering = ['-created_at']

        verbose_name = 'Email Subscription'

        verbose_name_plural = 'Email Subscriptions'


# import os

# from django.db import models
# from django.core.exceptions import ValidationError


# def validate_pdf(value):

#     extension = os.path.splitext(value.name)[1].lower()

#     if extension != '.pdf':
#         raise ValidationError(
#             'Only PDF files are allowed.'
#         )

# class PDFDocument(models.Model):

#     pdf_file = models.FileField(
#         upload_to='pdf_documents/',
#         validators=[validate_pdf]
#     )

#     uploaded_at = models.DateTimeField(
#         auto_now_add=True
#     )

#     def __str__(self):
#         return os.path.basename(self.pdf_file.name)

#     class Meta:

#         ordering = ['-uploaded_at']

#         verbose_name = 'PDF Document'

#         verbose_name_plural = 'PDF Documents'
