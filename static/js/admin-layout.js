// JavaScript para el layout de admin

document.addEventListener('DOMContentLoaded', function() {
    // Toggle sidebar en móvil
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebarToggleMobile = document.getElementById('sidebarToggleMobile');
    const sidebar = document.getElementById('sidebar');

    if (sidebarToggle) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.remove('show');
        });
    }

    if (sidebarToggleMobile) {
        sidebarToggleMobile.addEventListener('click', function() {
            sidebar.classList.toggle('show');
        });
    }

    // Cerrar sidebar al hacer clic fuera en móvil
    document.addEventListener('click', function(event) {
        if (window.innerWidth <= 991.98) {
            const isClickInsideSidebar = sidebar.contains(event.target);
            const isClickOnToggle = sidebarToggleMobile && sidebarToggleMobile.contains(event.target);
            
            if (!isClickInsideSidebar && !isClickOnToggle && sidebar.classList.contains('show')) {
                sidebar.classList.remove('show');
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
            const availableHeight = window.innerHeight - topbarHeight - footerHeight;
            contentWrapper.style.minHeight = availableHeight + 'px';
        }
    }

    adjustContentHeight();
    window.addEventListener('resize', adjustContentHeight);
});

