/**
 * Sistema de notificaciones en tiempo real con WebSockets
 */

document.addEventListener('DOMContentLoaded', function() {
    const protocol = window.location.protocol === 'https:' ? 'wss://' : 'ws://';
    const socketUrl = protocol + window.location.host + '/ws/notifications/';
    
    let socket = new WebSocket(socketUrl);
    let notificationCount = 0;
    const badge = document.getElementById('notification-badge');
    const list = document.getElementById('notification-list');


    socket.onmessage = function(e) {
        const data = JSON.parse(e.data);
        console.log('Mensaje recibido:', data);


        if (data.type === 'new_solicitud') {
            handleNewSolicitud(data);
        } else if (data.type === 'status_change') {
            handleStatusChange(data);
        }
    };

    socket.onclose = function(e) {
        console.error('Socket de notificaciones cerrado inesperadamente. Reintentando en 5 segundos...');
        setTimeout(function() {
            window.location.reload();
        }, 5000);
    };

    function handleStatusChange(data) {
        // Actualizar contador
        notificationCount++;
        if (badge) {
            badge.innerText = notificationCount;
            badge.classList.remove('d-none');
            badge.classList.add('animate__animated', 'animate__bounceIn');
        }

        // Mostrar SweetAlert2
        if (typeof Swal !== 'undefined') {
            let swalIcon = 'info';
            let swalColor = '#3085d6';

            if (data.nuevo_estado === 'aprobada') {
                swalIcon = 'success';
                swalColor = '#198754';
            } else if (data.nuevo_estado === 'observada') {
                swalIcon = 'warning';
                swalColor = '#ffc107';
            } else if (data.nuevo_estado === 'rechazada') {
                swalIcon = 'error';
                swalColor = '#dc3545';
            }

            Swal.fire({
                title: `ESTADO ACTUALIZADO`,
                html: `Tu solicitud: <strong>${data.titulo}</strong><br>Ahora está: <span class="badge" style="background-color: ${swalColor}">${data.nuevo_estado_display}</span>`,
                icon: swalIcon,
                toast: true,
                position: 'top-end',
                showConfirmButton: true,
                confirmButtonText: 'Ver Solicitud',
                timer: 15000,
                timerProgressBar: true
            }).then((result) => {
                if (result.isConfirmed) {
                    window.location.href = `/facultad/solicitudes/${data.id}/`;
                }
            });
        }

        // Agregar a la lista si existe
        if (list) {
            const emptyMsg = list.querySelector('.text-center.py-3');
            if (emptyMsg) emptyMsg.remove();

            const item = document.createElement('li');
            item.innerHTML = `
                <a class="dropdown-item py-3 border-bottom" href="/facultad/solicitudes/${data.id}/">
                    <div class="d-flex align-items-center">
                        <div class="flex-shrink-0">
                            <div class="bg-info text-white rounded-circle d-flex align-items-center justify-content-center" style="width: 40px; height: 40px;">
                                <i class="fas fa-sync-alt"></i>
                            </div>
                        </div>
                        <div class="flex-grow-1 ms-3">
                            <p class="mb-0 fw-bold text-truncate" style="max-width: 200px;">${data.titulo}</p>
                            <small class="text-muted d-block">Cambio a: ${data.nuevo_estado_display}</small>
                            <small class="text-primary" style="font-size: 0.7rem;">Hace un momento</small>
                        </div>
                    </div>
                </a>
            `;
            list.prepend(item);
        }
    }

    function handleNewSolicitud(data) {
        // Actualizar contador
        notificationCount++;
        if (badge) {
            badge.innerText = notificationCount;
            badge.classList.remove('d-none');
            badge.classList.add('animate__animated', 'animate__bounceIn');
        }

        // Mostrar SweetAlert2
        if (typeof Swal !== 'undefined') {
            const isCorrection = data.is_correction;
            const title = isCorrection ? 'SOLICITUD CORREGIDA' : 'NUEVA SOLICITUD';
            const msg = isCorrection ? 
                `Se ha vuelto a enviar la solicitud corregida:<br><strong>${data.titulo}</strong><br>Facultad: ${data.facultad}` :
                `Se ha recibido una nueva solicitud de tesis:<br><strong>${data.titulo}</strong><br>Facultad: ${data.facultad}`;

            Swal.fire({
                title: title,
                html: msg,
                icon: 'info',
                toast: true,
                position: 'top-end',
                showConfirmButton: true,
                confirmButtonText: 'Ver Detalle',
                timer: 10000,
                timerProgressBar: true
            }).then((result) => {
                if (result.isConfirmed) {
                    window.location.href = `/solicitudes/${data.id}/`;
                }
            });
        }

        // Agregar a la lista si existe
        if (list) {
            const emptyMsg = list.querySelector('.text-center.py-3');
            if (emptyMsg) emptyMsg.remove();

            const item = document.createElement('li');
            item.innerHTML = `
                <a class="dropdown-item py-3 border-bottom" href="/solicitudes/${data.id}/">
                    <div class="d-flex align-items-center">
                        <div class="flex-shrink-0">
                            <div class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center" style="width: 40px; height: 40px;">
                                <i class="fas fa-file-alt"></i>
                            </div>
                        </div>
                        <div class="flex-grow-1 ms-3">
                            <p class="mb-0 fw-bold text-truncate" style="max-width: 200px;">${data.titulo}</p>
                            <small class="text-muted d-block">${data.facultad}</small>
                            <small class="text-primary" style="font-size: 0.7rem;">Hace un momento</small>
                        </div>
                    </div>
                </a>
            `;
            list.prepend(item);
        }
    }
});
