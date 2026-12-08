from django.contrib import admin
from .models import *

admin.site.register(ProjectCategory)
admin.site.register(Project)
admin.site.register(ProjectImage)
admin.site.register(ProjectStructuralNarrative)
admin.site.register(StructuralNarrativeFeature)
admin.site.register(ProjectStructuralImage)
admin.site.register(StructuralImageFeature)
admin.site.register(ProjectFeatures)
admin.site.register(ProjectFeatureItem)
admin.site.register(ContactProjectType)
admin.site.register(Enquiry)
admin.site.register(Contact)
# admin.site.register(PDFDocument)