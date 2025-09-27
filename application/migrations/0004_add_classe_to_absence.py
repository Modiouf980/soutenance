# Generated manually to add classe field to Absence

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('application', '0003_classe_annee_scolaire_classe_description_and_more'),
    ]

    operations = [
        # Ajouter le champ classe à la table Absence existante
        migrations.AddField(
            model_name='absence',
            name='classe',
            field=models.ForeignKey(null=True, blank=True, on_delete=django.db.models.deletion.CASCADE, related_name='absences', to='application.classe'),
        ),
    ]
