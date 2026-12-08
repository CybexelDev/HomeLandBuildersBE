from django import forms
from django.forms import inlineformset_factory

from .models import (
    Project,
    ProjectCategory,
    ProjectStructuralNarrative,
    ProjectStructuralImage,
    ProjectFeatures,
    ProjectFeatureItem,
    ProjectImage,
)


class ExistingFileMixin:
    """
    On edit, don't re-validate a file that is already saved.
    Newly uploaded files are still validated as usual.
    """

    def _get_validation_exclusions(self):
        exclude = set(super()._get_validation_exclusions())

        for name, field in self.fields.items():
            if (
                isinstance(field, forms.FileField)
                and self.add_prefix(name) not in self.files   # no new upload
                and getattr(self.instance, name, None)        # already has a file
            ):
                exclude.add(name)

        return exclude


class ProjectCategoryForm(forms.ModelForm):

    class Meta:
        model = ProjectCategory
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Category name'}),
        }


class ProjectForm(ExistingFileMixin, forms.ModelForm):

    class Meta:
        model = Project
        fields = [
            'category',
            'subcategory_name',
            'title',
            'description',
            'land_area',
            'build_area',
            'status',
            'featured',
            'selected_project',
            'structural_system',
            'city',
            'year_of_completion',
            'gallery_title',
            'main_image',
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'main_image': forms.FileInput(attrs={'accept': 'image/*'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['category'].queryset = ProjectCategory.objects.all()

        self.fields['main_image'].required = True
        self.fields['subcategory_name'].required = False
        self.fields['year_of_completion'].required = False
        self.fields['gallery_title'].required = False


class NarrativeForm(forms.ModelForm):
    """Features are entered as Name/Value rows and handled in the view."""

    class Meta:
        model = ProjectStructuralNarrative
        fields = ['title', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class StructuralImageForm(ExistingFileMixin, forms.ModelForm):
    """Features are entered as Name/Value rows and handled in the view."""

    class Meta:
        model = ProjectStructuralImage
        fields = ['title', 'subtitle', 'image']
        widgets = {
            'image': forms.FileInput(attrs={'accept': 'image/*'}),
        }


class ProjectFeaturesForm(forms.ModelForm):

    class Meta:
        model = ProjectFeatures
        fields = ['title', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['title'].required = False
        self.fields['description'].required = False

    def clean(self):
        cleaned_data = super().clean()

        title = cleaned_data.get('title')
        description = cleaned_data.get('description')

        if bool(title) != bool(description):
            raise forms.ValidationError(
                'Enter both the project features title and description.'
            )

        return cleaned_data


class ProjectFeatureItemForm(ExistingFileMixin, forms.ModelForm):

    class Meta:
        model = ProjectFeatureItem
        fields = ['image', 'name', 'description']
        widgets = {
            'image': forms.FileInput(attrs={'accept': 'image/*'}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }


class ProjectImageForm(ExistingFileMixin, forms.ModelForm):

    class Meta:
        model = ProjectImage
        fields = ['title', 'description', 'image', 'display_order']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
            'image': forms.FileInput(attrs={'accept': 'image/*'}),
        }


# extra=0: cards are added with the "Add" buttons, so no blank card is forced
NarrativeFormSet = inlineformset_factory(
    Project, ProjectStructuralNarrative,
    form=NarrativeForm, extra=0, can_delete=True,
)

StructuralImageFormSet = inlineformset_factory(
    Project, ProjectStructuralImage,
    form=StructuralImageForm, extra=0, can_delete=True,
)

ProjectImageFormSet = inlineformset_factory(
    Project, ProjectImage,
    form=ProjectImageForm, extra=0, can_delete=True,
)

ProjectFeatureItemFormSet = inlineformset_factory(
    ProjectFeatures, ProjectFeatureItem,
    form=ProjectFeatureItemForm, extra=0, can_delete=True,
)



from django import forms

from .models import (
    ProjectCategory,
    ContactProjectType,
)



class ProjectCategoryForm(forms.ModelForm):

    class Meta:

        model = ProjectCategory

        fields = ['name', 'image']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-slate-200 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none',
                'placeholder': 'Enter category name',
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'w-full px-4 py-3 border border-slate-200 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none',
                'accept': 'image/jpeg,image/png,image/webp',
            }),
        }



class ContactProjectTypeForm(forms.ModelForm):

    class Meta:

        model = ContactProjectType

        fields = ['name']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-slate-200 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:outline-none',
                'placeholder': 'Enter project type',
            }),
        }

from django import forms

from .models import Enquiry, ContactProjectType


class EnquiryForm(forms.ModelForm):

    class Meta:

        model = Enquiry

        fields = [
            'full_name',
            'email',
            'project_type',
        ]

        widgets = {

            'full_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-slate-200 rounded-lg',
                'placeholder': 'Enter full name',
            }),

            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 border border-slate-200 rounded-lg',
                'placeholder': 'Enter email address',
            }),

            'project_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 border border-slate-200 rounded-lg',
            }),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['project_type'].queryset = (
            ContactProjectType.objects.order_by('name')
        )

        self.fields['project_type'].empty_label = 'Select Project Type'

        