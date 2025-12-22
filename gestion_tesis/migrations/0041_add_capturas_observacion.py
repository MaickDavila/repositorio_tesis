# Generated manually

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('gestion_tesis', '0040_add_dni_oficio_pdf_solicitud'),
    ]

    operations = [
        migrations.CreateModel(
            name='SolicitudObservacionCaptura',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID'
                )),
                ('imagen', models.ImageField(
                    help_text='Captura de pantalla en formato JPG, PNG o GIF (máx. 5MB)',
                    upload_to='observaciones_capturas/',
                    verbose_name='Captura de Pantalla'
                )),
                ('fecha_creacion', models.DateTimeField(
                    auto_now_add=True,
                    verbose_name='Fecha de creación'
                )),
                ('orden', models.PositiveIntegerField(
                    default=0,
                    help_text='Orden de visualización de la captura',
                    verbose_name='Orden'
                )),
                ('observacion', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='capturas',
                    to='gestion_tesis.solicitudobservacion',
                    verbose_name='Observación'
                )),
            ],
            options={
                'verbose_name': 'Captura de Observación',
                'verbose_name_plural': 'Capturas de Observaciones',
                'ordering': ['orden', 'fecha_creacion'],
            },
        ),
        migrations.AddIndex(
            model_name='solicitudobservacioncaptura',
            index=models.Index(
                fields=['observacion', 'orden'],
                name='gestion_tes_observa_orden_idx'
            ),
        ),
    ]
