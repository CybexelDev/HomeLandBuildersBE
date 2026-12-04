from django.db import models
from django.core.exceptions import ValidationError
import re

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

class ProjectCategory(models.Model):

    name = models.CharField(
        max_length=150,
        unique=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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

    category = models.ForeignKey(
        ProjectCategory,
        on_delete=models.PROTECT,
        related_name='projects'
    )

    title = models.CharField(
        max_length=255
    )

    subcategory_name = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    description = models.TextField()

    land_area = models.CharField(
        max_length=100
    )

    build_area = models.CharField(
        max_length=100
    )

    status = models.CharField(
        max_length=20,
        choices=PROJECT_STATUS_CHOICES,
        default='inprogress'
    )

    structural_system = models.CharField(
        max_length=255
    )

    city = models.CharField(
        max_length=150
    )

    year_of_completion = models.PositiveIntegerField(
        blank=True,
        null=True
    )

    gallery_title = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    main_image = models.ImageField(
        upload_to='homeland/projects/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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
        max_length=255
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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
        max_length=255
    )

    value = models.CharField(
        max_length=255
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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
        max_length=255
    )

    subtitle = models.CharField(
        max_length=255
    )

    image = models.ImageField(
        upload_to='homeland/projects/structural_images/'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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
        max_length=255
    )

    value = models.CharField(
        max_length=255
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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
        max_length=255
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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
        upload_to='homeland/projects/features/'
    )

    name = models.CharField(
        max_length=255
    )

    description = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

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
        max_length=255
    )

    description = models.TextField(
        blank=True
    )

    image = models.ImageField(
        upload_to='homeland/projects/gallery/'
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"{self.title} - {self.project.title}"

    class Meta:
        ordering = ['display_order', '-created_at']
        verbose_name = 'Project Image'
        verbose_name_plural = 'Project Images'




class Enquiry(models.Model):

    full_name = models.CharField(
        max_length=255,
        validators=[validate_full_name]
    )

    email = models.EmailField(
        max_length=254
    )

    project_type = models.ForeignKey(
        ProjectCategory,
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
        ProjectCategory,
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