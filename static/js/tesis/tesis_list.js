document.addEventListener('DOMContentLoaded', function() {
    // Filtrado automático al cambiar el select de estados
    const estadoSelect = document.getElementById('estado-select');
    if (estadoSelect) {
        estadoSelect.addEventListener('change', function() {
            document.getElementById('search-form').submit();
        });
    }
    
    // Conservar los parámetros de búsqueda en la paginación
    const paginationLinks = document.querySelectorAll('.pagination .page-link');
    const searchParams = new URLSearchParams(window.location.search);
    const searchQuery = searchParams.get('search') || '';
    const estadoFilter = searchParams.get('estado') || '';
    
    if ((searchQuery || estadoFilter) && paginationLinks.length > 0) {
        paginationLinks.forEach(link => {
            if (link.href.includes('?page=') || link.href.includes('#')) {
                const url = new URL(link.href);
                const pageParam = url.searchParams.get('page');
                
                // Crear nueva URL con todos los parámetros
                const newUrl = new URL(window.location.href);
                if (pageParam) {
                    newUrl.searchParams.set('page', pageParam);
                } else {
                    newUrl.searchParams.delete('page');
                }
                
                if (searchQuery) {
                    newUrl.searchParams.set('search', searchQuery);
                }
                
                if (estadoFilter) {
                    newUrl.searchParams.set('estado', estadoFilter);
                }
                
                link.href = newUrl.toString();
            }
        });
    }
    
    // Cambio entre vista de cuadrícula y lista
    const gridViewBtn = document.getElementById('grid-view-btn');
    const listViewBtn = document.getElementById('list-view-btn');
    
    // Cargar preferencia de vista guardada
    const viewMode = localStorage.getItem('tesisViewMode') || 'grid';
    if (viewMode === 'list') {
        document.body.classList.add('list-mode');
        gridViewBtn.classList.remove('active');
        listViewBtn.classList.add('active');
    }
    
    // Manejar cambio a vista de cuadrícula
    gridViewBtn.addEventListener('click', function() {
        document.body.classList.remove('list-mode');
        localStorage.setItem('tesisViewMode', 'grid');
        gridViewBtn.classList.add('active');
        listViewBtn.classList.remove('active');
    });
    
    // Manejar cambio a vista de lista
    listViewBtn.addEventListener('click', function() {
        document.body.classList.add('list-mode');
        localStorage.setItem('tesisViewMode', 'list');
        gridViewBtn.classList.remove('active');
        listViewBtn.classList.add('active');
    });
});