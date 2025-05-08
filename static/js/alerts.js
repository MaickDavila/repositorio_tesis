/**
 * Funcionalidades de SweetAlert2 para el sistema de alertas y notificaciones
 */

// Configuración personalizada por defecto para todas las alertas
const sweetAlertCustomOptions = {
    confirmButtonColor: '#2a9d8f', // Verde primario
    cancelButtonColor: '#e76f51', // Rojo anaranjado peligro
    focusConfirm: false,
    heightAuto: false,
    backdrop: true,
    allowOutsideClick: true,
    customClass: {
        popup: 'animated-popup',
        confirmButton: 'btn-confirm',
        cancelButton: 'btn-cancel'
    }
};

// Aplica configuración personalizada a SweetAlert2
Swal.mixin(sweetAlertCustomOptions);

// Función para confirmar cierre de sesión (nuevo método con formulario POST)
function confirmLogout(event) {
    event.preventDefault();
    
    Swal.fire({
        title: '¿Cerrar sesión?',
        text: '¿Estás seguro que deseas cerrar tu sesión?',
        icon: 'question',
        showCancelButton: true,
        confirmButtonText: 'Sí, cerrar sesión',
        cancelButtonText: 'Cancelar',
        allowOutsideClick: true,
        showClass: {
            popup: 'animate__animated animate__fadeInDown animate__faster'
        },
        hideClass: {
            popup: 'animate__animated animate__fadeOutUp animate__faster'
        }
    }).then((result) => {
        if (result.isConfirmed) {
            // Usar el formulario de logout en lugar de redirección directa
            document.getElementById('logoutForm').submit();
        }
    });
}

// Función para mostrar un mensaje de error en el formulario de login
function showLoginError(message) {
    Swal.fire({
        icon: 'error',
        title: 'Error de autenticación',
        text: message,
        confirmButtonText: 'Intentar de nuevo',
        allowOutsideClick: true,
        showClass: {
            popup: 'animate__animated animate__shakeX'
        }
    });
}

// Función para mostrar notificación de bienvenida
function showWelcomeMessage(username) {
    Swal.fire({
        icon: 'success',
        title: `¡Bienvenido, ${username}!`,
        text: 'Has iniciado sesión correctamente.',
        timer: 3000,
        timerProgressBar: false,
        showConfirmButton: false,
        position: 'center',
        allowOutsideClick: true,
        showClass: {
            popup: 'animate__animated animate__fadeIn animate__faster'
        },
        hideClass: {
            popup: 'animate__animated animate__fadeOut animate__faster'
        }
    });
}

// Mostrar mensaje de notificación de tipo toast
function showToast(message, icon = 'info') {
    const Toast = Swal.mixin({
        toast: true,
        position: 'top-end',
        showConfirmButton: false,
        timer: 3000,
        timerProgressBar: true,
        allowOutsideClick: true,
        iconColor: getColorForIcon(icon),
        didOpen: (toast) => {
            toast.addEventListener('mouseenter', Swal.stopTimer)
            toast.addEventListener('mouseleave', Swal.resumeTimer)
        },
        // Clases personalizadas para el toast
        customClass: {
            popup: 'compact-toast',
            title: 'compact-toast-title'
        }
    });

    Toast.fire({
        icon: icon,
        title: message
    });
}
 
// Función para obtener el color adecuado según el tipo de ícono
function getColorForIcon(icon) {
    switch (icon) {
        case 'success':
            return '#2d936c'; // Verde éxito
        case 'error':
            return '#e76f51'; // Rojo anaranjado peligro
        case 'warning':
            return '#e9c46a'; // Amarillo advertencia
        case 'info':
            return '#4d908e'; // Verde azulado información
        case 'question':
            return '#264653'; // Azul oscuro
        default:
            return '#4d908e'; // Verde azulado por defecto
    }
}

// Inicializar los eventos cuando el DOM esté cargado
document.addEventListener('DOMContentLoaded', function() {
    // Configurar confirmación para el botón de logout
    const logoutLinks = document.querySelectorAll('a[href*="logout"]');
    logoutLinks.forEach(link => {
        link.addEventListener('click', confirmLogout);
    });
});