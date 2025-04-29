from django import forms


class LoginForm(forms.Form):
    """
    Formulario personalizado para el login de usuarios.
    No extiende de AuthenticationForm de Django.
    """
    username = forms.CharField(
        label="Usuario",
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tu nombre de usuario',
                'autofocus': True,
                'autocomplete': 'username'
            }
        )
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Ingresa tu contraseña',
                'autocomplete': 'current-password'
            }
        )
    )