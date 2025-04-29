from django import forms
from django.db.models import Q
from gestion_tesis.models.tesis import Tesis

class ExportacionForm(forms.Form):
    """Formulario para exportar tesis"""
    incluir_exportadas = forms.BooleanField(
        required=False, 
        initial=False,
        label="Incluir tesis previamente exportadas",
        help_text="Si se marca, se incluirán también tesis que ya han sido exportadas anteriormente."
    )
    
    fecha_desde = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="Fecha desde",
        help_text="Filtrar tesis creadas a partir de esta fecha."
    )
    
    fecha_hasta = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="Fecha hasta",
        help_text="Filtrar tesis creadas hasta esta fecha."
    )
    
    facultad = forms.MultipleChoiceField(
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control select2'}),
        label="Facultades",
        help_text="Seleccione las facultades de las tesis a exportar."
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Cargar dinámicamente las opciones para facultades
        from gestion_tesis.models.facultad import Facultad
        self.fields['facultad'].choices = [(f.id, f.nombre) for f in Facultad.objects.all()]
    
    def get_tesis_para_exportar(self):
        """Obtiene las tesis que cumplen con los criterios de exportación"""
        # Siempre filtramos por tesis aprobadas
        query = Q(estado='aprobada')
        
        # Aplicar filtro de tesis ya exportadas
        if not self.cleaned_data.get('incluir_exportadas'):
            # Subconsulta para obtener IDs de tesis ya exportadas
            from gestion_tesis.models.exportacion import TesisExportada
            tesis_exportadas_ids = TesisExportada.objects.values_list('tesis_id', flat=True).distinct()
            query &= ~Q(id__in=tesis_exportadas_ids)
        
        # Filtro por fechas
        if self.cleaned_data.get('fecha_desde'):
            query &= Q(fecha_creacion__date__gte=self.cleaned_data['fecha_desde'])
        
        if self.cleaned_data.get('fecha_hasta'):
            query &= Q(fecha_creacion__date__lte=self.cleaned_data['fecha_hasta'])
        
        # Filtro por facultades
        if self.cleaned_data.get('facultad'):
            query &= Q(facultad_id__in=self.cleaned_data['facultad'])
        
        return Tesis.objects.filter(query) 