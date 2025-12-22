# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gestion_tesis', '0038_add_recepcionado_estado_solicitud'),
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
                    ('observada', 'Observada')
                ],
                default='pendiente',
                max_length=12,
                verbose_name='Estado'
            ),
        ),
        migrations.AlterField(
            model_name='solicitudhistorialestado',
            name='estado_anterior',
            field=models.CharField(
                blank=True,
                choices=[
                    ('pendiente', 'Pendiente'),
                    ('recepcionado', 'Recepcionado'),
                    ('aprobada', 'Aprobada'),
                    ('observada', 'Observada')
                ],
                max_length=12,
                null=True,
                verbose_name='Estado Anterior'
            ),
        ),
        migrations.AlterField(
            model_name='solicitudhistorialestado',
            name='estado_nuevo',
            field=models.CharField(
                choices=[
                    ('pendiente', 'Pendiente'),
                    ('recepcionado', 'Recepcionado'),
                    ('aprobada', 'Aprobada'),
                    ('observada', 'Observada')
                ],
                max_length=12,
                verbose_name='Estado Nuevo'
            ),
        ),
        migrations.AlterField(
            model_name='solicitudobservacion',
            name='tipo',
            field=models.CharField(
                choices=[
                    ('observacion', 'Observación'),
                    ('correccion', 'Corrección'),
                    ('aprobacion', 'Aprobación')
                ],
                default='observacion',
                max_length=20,
                verbose_name='Tipo de observación'
            ),
        ),
    ]
