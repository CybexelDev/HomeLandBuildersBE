
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        (
            'admin_panel',
            '0007_contactprojecttype_alter_contact_project_type_and_more'
        ),
    ]

    operations = [

        # Add featured field to Project
        migrations.AddField(
            model_name='project',
            name='featured',
            field=models.BooleanField(default=False),
        ),

        # Add selected_project field to Project
        migrations.AddField(
            model_name='project',
            name='selected_project',
            field=models.BooleanField(default=False),
        ),

        # Update Django's migration state without
        # rebuilding the already-correct SQLite column.
        migrations.SeparateDatabaseAndState(

            database_operations=[],

            state_operations=[
                migrations.AlterField(
                    model_name='enquiry',
                    name='project_type',
                    field=models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name='enquiries',
                        to='admin_panel.contactprojecttype',
                    ),
                ),
            ],
        ),
    ]
