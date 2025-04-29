/**
 * Funcionalidades avanzadas para formularios
 * Este archivo contiene funciones para mejorar la experiencia de usuario
 * en los formularios del Repositorio de Tesis
 */

document.addEventListener('DOMContentLoaded', function() {
    // Inicializar todos los componentes de formularios avanzados
    initFormComponents();
});

/**
 * Inicializa todos los componentes de formularios en la página
 */
function initFormComponents() {
    // Inicializar contadores de caracteres
    initCharacterCounters();
    
    // Inicializar selectores de archivos personalizados
    initCustomFileInputs();
    
    // Inicializar botones con efecto ripple
    initRippleButtons();
    
    // Inicializar tooltips para los campos del formulario
    initFormTooltips();
    
    // Inicializar etiquetas flotantes
    initFloatingLabels();
}

/**
 * Inicializa contadores de caracteres para textareas y campos de texto
 */
function initCharacterCounters() {
    const elements = document.querySelectorAll('[data-character-counter]');
    
    elements.forEach(function(element) {
        // Obtener el límite de caracteres (si existe)
        const maxLength = element.getAttribute('maxlength') || 0;
        
        // Crear el contador
        const counter = document.createElement('span');
        counter.classList.add('character-count');
        
        // Insertar el contador después del elemento
        element.parentNode.style.position = 'relative';
        element.parentNode.appendChild(counter);
        
        // Función para actualizar el contador
        const updateCounter = function() {
            const length = element.value.length;
            counter.textContent = length + (maxLength > 0 ? '/' + maxLength : '');
            
            // Añadir clases según la longitud
            counter.classList.remove('warning', 'danger');
            
            if (maxLength > 0) {
                const percentage = length / maxLength;
                if (percentage >= 0.9) {
                    counter.classList.add('danger');
                } else if (percentage >= 0.7) {
                    counter.classList.add('warning');
                }
            }
        };
        
        // Actualizar inicialmente y en eventos de entrada
        updateCounter();
        element.addEventListener('input', updateCounter);
    });
}

/**
 * Inicializa inputs de archivo personalizados
 */
function initCustomFileInputs() {
    const fileInputs = document.querySelectorAll('.custom-file-input');
    
    fileInputs.forEach(function(input) {
        const container = input.closest('.custom-file-container');
        
        if (container) {
            const nameElement = container.querySelector('.custom-file-name');
            
            // Evento para actualizar el nombre del archivo seleccionado
            input.addEventListener('change', function() {
                if (input.files.length > 0) {
                    let fileNames = [];
                    for (let i = 0; i < input.files.length; i++) {
                        fileNames.push(input.files[i].name);
                    }
                    
                    nameElement.textContent = fileNames.join(', ');
                    container.classList.add('has-file');
                } else {
                    nameElement.textContent = 'Ningún archivo seleccionado';
                    container.classList.remove('has-file');
                }
            });
        }
    });
}

/**
 * Inicializa efectos de ondulación (ripple) en botones
 */
function initRippleButtons() {
    const buttons = document.querySelectorAll('.btn-ripple');
    
    buttons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            const x = e.clientX - e.target.getBoundingClientRect().left;
            const y = e.clientY - e.target.getBoundingClientRect().top;
            
            const ripple = document.createElement('span');
            ripple.classList.add('ripple-effect');
            ripple.style.top = y + 'px';
            ripple.style.left = x + 'px';
            
            this.appendChild(ripple);
            
            setTimeout(function() {
                ripple.remove();
            }, 600);
        });
    });
}

/**
 * Inicializa tooltips de Bootstrap para campos de formulario
 */
function initFormTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Inicializa comportamiento de etiquetas flotantes para inputs
 */
function initFloatingLabels() {
    const inputs = document.querySelectorAll('.slide-input');
    
    inputs.forEach(function(input) {
        // Verificar si el input tiene contenido al cargar
        if (input.value.trim() !== '') {
            input.classList.add('has-value');
        }
        
        // Evento para controlar la clase has-value
        input.addEventListener('input', function() {
            if (this.value.trim() !== '') {
                this.classList.add('has-value');
            } else {
                this.classList.remove('has-value');
            }
        });
    });
}

/**
 * Valida un formulario completo y muestra mensajes de error
 * @param {HTMLFormElement} form - El formulario a validar
 * @returns {boolean} - Retorna true si el formulario es válido
 */
function validateForm(form) {
    // Eliminamos clases de validación previas
    form.querySelectorAll('.is-invalid, .is-valid').forEach(function(el) {
        el.classList.remove('is-invalid', 'is-valid');
    });
    
    // Removemos mensajes de error previos
    form.querySelectorAll('.invalid-feedback').forEach(function(el) {
        el.remove();
    });
    
    let isValid = true;
    
    // Recorremos todos los campos del formulario
    form.querySelectorAll('input, select, textarea').forEach(function(field) {
        // Validamos solo campos visibles con el atributo required
        if (field.hasAttribute('required') && !field.disabled && field.offsetParent !== null) {
            let fieldIsValid = true;
            
            // Validación por tipo de campo
            switch(field.type) {
                case 'email':
                    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    fieldIsValid = emailPattern.test(field.value);
                    break;
                    
                case 'tel':
                    const telPattern = /^\d{9,}$/;
                    fieldIsValid = telPattern.test(field.value.replace(/[\s-]/g, ''));
                    break;
                    
                case 'number':
                    fieldIsValid = !isNaN(field.value) && field.value.trim() !== '';
                    
                    if (field.hasAttribute('min') && fieldIsValid) {
                        fieldIsValid = Number(field.value) >= Number(field.getAttribute('min'));
                    }
                    
                    if (field.hasAttribute('max') && fieldIsValid) {
                        fieldIsValid = Number(field.value) <= Number(field.getAttribute('max'));
                    }
                    break;
                    
                default:
                    fieldIsValid = field.value.trim() !== '';
            }
            
            // Marcamos el campo como válido o inválido
            if (fieldIsValid) {
                field.classList.add('is-valid');
            } else {
                field.classList.add('is-invalid');
                isValid = false;
                
                // Crear mensaje de error si no existe
                if (!field.nextElementSibling || !field.nextElementSibling.classList.contains('invalid-feedback')) {
                    const errorMessage = document.createElement('div');
                    errorMessage.classList.add('invalid-feedback');
                    errorMessage.textContent = 'Este campo es obligatorio.';
                    field.parentNode.insertBefore(errorMessage, field.nextSibling);
                }
            }
        }
        
        // Validación de patrones personalizados
        if (field.hasAttribute('pattern') && field.value.trim() !== '') {
            const pattern = new RegExp(field.getAttribute('pattern'));
            const patternIsValid = pattern.test(field.value);
            
            if (!patternIsValid) {
                field.classList.add('is-invalid');
                isValid = false;
                
                // Crear mensaje de error de patrón
                if (!field.nextElementSibling || !field.nextElementSibling.classList.contains('invalid-feedback')) {
                    const errorMessage = document.createElement('div');
                    errorMessage.classList.add('invalid-feedback');
                    errorMessage.textContent = field.getAttribute('data-error-message') || 'El formato ingresado no es válido.';
                    field.parentNode.insertBefore(errorMessage, field.nextSibling);
                }
            }
        }
    });
    
    // Si el formulario no es válido, mostrar alerta
    if (!isValid) {
        Swal.fire({
            icon: 'error',
            title: 'Error de validación',
            text: 'Por favor, completa correctamente todos los campos requeridos.',
            confirmButtonText: 'Entendido'
        });
        
        // Hacer scroll al primer campo con error
        const firstError = form.querySelector('.is-invalid');
        if (firstError) {
            firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
            firstError.focus();
        }
    }
    
    return isValid;
}

/**
 * Añade efectos visuales cuando un formulario se está enviando
 * @param {HTMLFormElement} form - El formulario a procesar
 */
function processFormSubmit(form) {
    // Deshabilitar el botón de envío
    const submitButton = form.querySelector('button[type="submit"]');
    
    if (submitButton) {
        // Guardar el texto original
        if (!submitButton.hasAttribute('data-original-text')) {
            submitButton.setAttribute('data-original-text', submitButton.innerHTML);
        }
        
        // Cambiar el texto y deshabilitar
        submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Procesando...';
        submitButton.disabled = true;
    }
    
    // Deshabilitar todos los campos del formulario
    form.querySelectorAll('input, select, textarea, button').forEach(function(field) {
        field.disabled = true;
    });
    
    // Añadir clase de procesamiento al formulario
    form.classList.add('processing');
}

/**
 * Restaura un formulario después de procesarlo
 * @param {HTMLFormElement} form - El formulario a restaurar
 */
function resetFormSubmit(form) {
    // Habilitar el botón de envío
    const submitButton = form.querySelector('button[type="submit"]');
    
    if (submitButton) {
        // Restaurar texto original
        if (submitButton.hasAttribute('data-original-text')) {
            submitButton.innerHTML = submitButton.getAttribute('data-original-text');
        }
        submitButton.disabled = false;
    }
    
    // Habilitar todos los campos del formulario
    form.querySelectorAll('input, select, textarea, button').forEach(function(field) {
        if (!field.classList.contains('permanently-disabled')) {
            field.disabled = false;
        }
    });
    
    // Quitar clase de procesamiento
    form.classList.remove('processing');
}