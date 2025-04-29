from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.urls import reverse_lazy

from gestion_tesis.forms import UserProfileForm, CustomPasswordChangeForm
from gestion_tesis.mixins import BreadcrumbMixin


class ProfileView(LoginRequiredMixin, BreadcrumbMixin, View):
    """
    Vista para mostrar y editar el perfil del usuario.
    """
    template_name = 'auth/profile.html'
    login_url = '/auth/login/'
    
    breadcrumbs = [
        {'title': 'Inicio', 'url': reverse_lazy('home')},
        {'title': 'Mi Perfil', 'url': None}
    ]
    
    def get_context_data(self):
        return {
            'breadcrumbs': self.get_breadcrumbs()
        }
    
    def get(self, request):
        profile_form = UserProfileForm(instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user)
        
        context = self.get_context_data()
        context.update({
            'active_tab': 'perfil',
            'profile_form': profile_form,
            'password_form': password_form,
        })
        
        return render(request, self.template_name, context)
    
    def post(self, request):
        active_tab = request.POST.get('active_tab', 'perfil')
        
        # Inicializar ambos formularios
        profile_form = UserProfileForm(instance=request.user)
        password_form = CustomPasswordChangeForm(user=request.user)
        
        if 'profile_submit' in request.POST:
            # Formulario de perfil enviado
            profile_form = UserProfileForm(request.POST, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Tu perfil ha sido actualizado con éxito.')
                return redirect('auth:profile')
            else:
                active_tab = 'perfil'
                messages.error(request, 'Por favor corrige los errores en el formulario.')
        
        elif 'password_submit' in request.POST:
            # Formulario de cambio de contraseña enviado
            password_form = CustomPasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                user = password_form.save()
                # Mantener la sesión activa después del cambio de contraseña
                update_session_auth_hash(request, user)
                messages.success(request, 'Tu contraseña ha sido actualizada con éxito.')
                return redirect('auth:profile')
            else:
                active_tab = 'password'
                messages.error(request, 'Por favor corrige los errores en el formulario.')
        
        context = self.get_context_data()
        context.update({
            'active_tab': active_tab,
            'profile_form': profile_form,
            'password_form': password_form,
        })
        
        return render(request, self.template_name, context) 