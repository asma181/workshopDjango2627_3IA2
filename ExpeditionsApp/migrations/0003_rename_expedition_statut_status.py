from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("ExpeditionsApp", "0002_expedition_created_at_expedition_updated_at_and_more"),
    ]

    operations = [
        migrations.RenameField(
            model_name="expedition",
            old_name="statut",
            new_name="status",
        ),
    ]
