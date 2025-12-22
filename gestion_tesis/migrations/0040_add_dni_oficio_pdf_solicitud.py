# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('gestion_tesis', '0039_remove_rechazada_estado_solicitud'),
    ]

    operations = [
        migrations.AddField(
            model_name='solicitudtesis',
            name='dni_pdf',
            field=models.FileField(
                blank=True,
                help_text='Documento de identidad (DNI) en formato PDF',
                null=True,
                upload_to='tesis/',
                verbose_name='DNI PDF'
            ),
        ),
        migrations.AddField(
            model_name='solicitudtesis',
            name='oficio_pdf',
            field=models.FileField(
                blank=True,
                help_text='Oficio en formato PDF',
                null=True,
                upload_to='tesis/',
                verbose_name='Oficio PDF'
            ),
        ),
    ]
