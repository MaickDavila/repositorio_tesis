from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm


class UserProfileForm(forms.ModelForm):
    """
    Formulario para editar información básica del perfil de usuario.
    """
    first_name = forms.CharField(
        label="Nombres",
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tus nombres',
            }
        )
    )
    last_name = forms.CharField(
        label="Apellidos",
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tus apellidos',
            }
        )
    )
    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tu correo electrónico',
            }
        )
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']


class CustomPasswordChangeForm(PasswordChangeForm):
    """
    Formulario personalizado para cambiar la contraseña con estilos Bootstrap.
    """
    old_password = forms.CharField(
        label="Contraseña actual",
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tu contraseña actual'
            }
        )
    )
    new_password1 = forms.CharField(
        label="Nueva contraseña",
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tu nueva contraseña'
            }
        ),
        help_text="Tu contraseña debe tener al menos 8 caracteres y no puede ser similar a tu información personal."
    )
    new_password2 = forms.CharField(
        label="Confirmar nueva contraseña",
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Confirma tu nueva contraseña'
            }
        )
    ) 