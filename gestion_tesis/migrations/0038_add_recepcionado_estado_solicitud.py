# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gestion_tesis', '0037_perfilusuario'),
    ]

    operations = [
        migrations.AlterField(
            model_name='solicitudtesis',
            name='estado',
            field=models.CharField(
                choices=[
                    ('pendiente', 'Pendiente'),
                    ('recepcionado', 'Recepcionado'),
                    ('aprobada', 'Aprobada'),
                    ('observada', 'Observada'),
                    ('rechazada', 'Rechazada')
                ],
                default='pendiente',
                max_length=12,
                verbose_name='Estado'
            ),
        ),
    ]
