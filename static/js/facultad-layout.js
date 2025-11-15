/**
 * JavaScript para el layout de facultad
 * Maneja el toggle del sidebar en dispositivos móviles
 */

document.addEventListener('DOMContentLoaded', function() {
    const sidebar = document.getElementById('sidebar');
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebarToggleMobile = document.getElementById('sidebarToggleMobile');

    // Toggle sidebar en móviles
    if (sidebarToggleMobile) {
        sidebarToggleMobile.addEventListener('click', function() {
            if (sidebar) {
                sidebar.classList.toggle('show');
            }
        });
    }

    // Cerrar sidebar al hacer clic en el botón de cerrar
    if (sidebarToggle) {
        sidebarToggle.addEventListener('click', function() {
            if (sidebar) {
                sidebar.classList.remove('show');
            }
        });
    }

    // Cerrar sidebar al hacer clic fuera en móviles
    document.addEventListener('click', function(event) {
        if (window.innerWidth <= 991.98) {
            if (sidebar && sidebar.classList.contains('show')) {
                const isClickInsideSidebar = sidebar.contains(event.target);
                const isClickOnToggle = sidebarToggleMobile && sidebarToggleMobile.contains(event.target);
                
                if (!isClickInsideSidebar && !isClickOnToggle) {
                    sidebar.classList.remove('show');
                }
            }
        }
    });

    // Ajustar altura del contenido según el viewport
    function adjustContentHeight() {
        const contentWrapper = document.querySelector('.content-wrapper');
        if (contentWrapper) {
            const topbar = document.querySelector('.topbar');
            const footer = document.querySelector('.footer');
            const topbarHeight = topbar ? topbar.offsetHeight : 0;
            const footerHeight = footer ? footer.offsetHeight : 0;
            const windowHeight = window.innerHeight;
            
            // No es necesario ajustar altura, el flexbox ya lo maneja
        }
    }

    window.addEventListener('resize', adjustContentHeight);
    adjustContentHeight();
});

