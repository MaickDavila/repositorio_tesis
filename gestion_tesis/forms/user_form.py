from django import forms
from django.contrib.auth.models import User, Group
from ..models.perfil_usuario import PerfilUsuario
from ..models.facultad import Facultad


class UserForm(forms.ModelForm):
    """
    Formulario base para gestionar usuarios (editar).
    """
    first_name = forms.CharField(
        label="Nombres",
        required=True,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Nombres'})
    )
    last_name = forms.CharField(
        label="Apellidos",
        required=True,
        widget=forms.TextInput(
            attrs={'class': 'form-control', 'placeholder': 'Apellidos'})
    )
    email = forms.EmailField(
        label="Correo Electrónico",
        required=True,
        widget=forms.EmailInput(
            attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'})
    )
    rol = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        label="Rol / Grupo",
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    facultad = forms.ModelChoiceField(
        queryset=Facultad.objects.all(),
        label="Facultad",
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text="Solo necesario si el rol es 'facultad'"
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de usuario'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            # Pre-poblar el rol
            role_group = self.instance.groups.first()
            if role_group:
                self.fields['rol'].initial = role_group

            # Pre-poblar la facultad
            try:
                perfil = self.instance.perfil
                if perfil.facultad:
                    self.fields['facultad'].initial = perfil.facultad
            except PerfilUsuario.DoesNotExist:
                pass

    def clean(self):
        cleaned_data = super().clean()
        rol = cleaned_data.get('rol')
        facultad = cleaned_data.get('facultad')

        if rol and rol.name == 'facultad' and not facultad:
            self.add_error(
                'facultad', 'Debes seleccionar una facultad para el rol de facultad.')

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Actualizar grupos
            user.groups.clear()
            rol = self.cleaned_data.get('rol')
            if rol:
                user.groups.add(rol)
                # Si es admin, también darle permisos de staff para entrar al admin de django si fuera necesario
                if rol.name == 'admin':
                    user.is_staff = True
                    user.is_superuser = True
                else:
                    user.is_staff = False
                    user.is_superuser = False
                user.save()

            # Actualizar PerfilUsuario
            facultad = self.cleaned_data.get('facultad')
            perfil, created = PerfilUsuario.objects.get_or_create(usuario=user)
            perfil.facultad = facultad
            perfil.save()

        return user


class UserCreateForm(UserForm):
    """
    Formulario para la creación de nuevos usuarios (incluye contraseña).
    """
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': 'Contraseña'}),
        required=True
    )
    confirm_password = forms.CharField(
        label="Confirmar Contraseña",
        widget=forms.PasswordInput(
            attrs={'class': 'form-control', 'placeholder': 'Confirmar contraseña'}),
        required=True
    )

    class Meta(UserForm.Meta):
        fields = UserForm.Meta.fields + ['password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            self.add_error('confirm_password', "Las contraseñas no coinciden.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            # El guardado de grupos y perfil se maneja en el save de la clase padre
            self.instance = user  # Asegurar que instance sea el usuario guardado
            super().save(commit=True)
        return user
