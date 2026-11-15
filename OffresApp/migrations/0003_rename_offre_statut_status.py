from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("OffresApp", "0002_offre_created_at_offre_updated_at_alter_offre_statut"),
    ]

    operations = [
        migrations.RenameField(
            model_name="offre",
            old_name="statut",
            new_name="status",
        ),
    ]
