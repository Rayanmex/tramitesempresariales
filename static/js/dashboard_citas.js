// ============================================
// DASHBOARD CITAS - JAVASCRIPT
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    
    // ===== CONFIRMAR CITA =====
    window.confirmarCita = function(citaId) {
        if (confirm('¿Estás seguro de confirmar esta cita?')) {
            window.location.href = `/citas/confirmar/${citaId}/`;
        }
    };
    
    // ===== MODAL DE RECHAZO =====
    const modalRechazo = document.getElementById('modalRechazo');
    const citaIdInput = document.getElementById('citaRechazoId');
    const nombreSpan = document.getElementById('nombreRechazo');
    const motivoTextarea = document.getElementById('motivoRechazo');
    
    window.abrirModalRechazo = function(citaId, nombre) {
        modalRechazo.classList.add('active');
        citaIdInput.value = citaId;
        nombreSpan.textContent = nombre;
        motivoTextarea.value = '';
        document.body.style.overflow = 'hidden';
    };
    
    window.cerrarModalRechazo = function() {
        modalRechazo.classList.remove('active');
        document.body.style.overflow = '';
    };
    
    // Cerrar modal de rechazo al hacer clic fuera
    modalRechazo.addEventListener('click', function(e) {
        if (e.target === this) {
            cerrarModalRechazo();
        }
    });
    
    // ===== MODAL DE VER DETALLE =====
    const modalDetalle = document.getElementById('modalDetalle');
    
    window.abrirModalDetalle = function(citaId) {
        // Mostrar loading
        document.getElementById('detalleLoading').classList.remove('hidden');
        document.getElementById('detalleContenido').classList.add('hidden');
        modalDetalle.classList.add('active');
        document.body.style.overflow = 'hidden';
        
        // Cargar datos via AJAX
        fetch(`/citas/api/detalle/${citaId}/`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('detalleNombre').textContent = data.nombre;
                    document.getElementById('detalleEmail').textContent = data.email;
                    document.getElementById('detalleTelefono').textContent = data.telefono;
                    document.getElementById('detalleFecha').textContent = data.fecha;
                    document.getElementById('detalleHora').textContent = data.hora;
                    document.getElementById('detalleEmpresa').textContent = data.empresa || 'No especificada';
                    document.getElementById('detalleDescripcion').textContent = data.descripcion || 'Sin descripción';
                    
                    // Estado con badge
                    const estadoBadge = document.getElementById('detalleEstado');
                    estadoBadge.className = `estado-badge ${data.estado}`;
                    estadoBadge.innerHTML = `<i class="fas ${data.estado_icono} mr-1"></i> ${data.estado_display}`;
                    
                    // Servicio
                    document.getElementById('detalleServicio').textContent = data.servicio || 'No especificado';
                    
                    // Municipio
                    document.getElementById('detalleMunicipio').textContent = data.municipio || 'No especificado';
                    
                    // Fecha de solicitud
                    document.getElementById('detalleSolicitud').textContent = data.fecha_solicitud || 'No disponible';
                    
                    document.getElementById('detalleLoading').classList.add('hidden');
                    document.getElementById('detalleContenido').classList.remove('hidden');
                } else {
                    alert('Error al cargar los detalles de la cita');
                    cerrarModalDetalle();
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Error al cargar los detalles de la cita');
                cerrarModalDetalle();
            });
    };
    
    window.cerrarModalDetalle = function() {
        modalDetalle.classList.remove('active');
        document.body.style.overflow = '';
    };
    
    // Cerrar modal de detalle al hacer clic fuera
    modalDetalle.addEventListener('click', function(e) {
        if (e.target === this) {
            cerrarModalDetalle();
        }
    });
    
    // ===== VALIDAR FORMULARIO DE RECHAZO =====
    const formRechazo = document.getElementById('formRechazo');
    if (formRechazo) {
        formRechazo.addEventListener('submit', function(e) {
            const motivo = motivoTextarea.value.trim();
            if (!motivo) {
                e.preventDefault();
                alert('❌ Debes escribir un motivo para rechazar la cita.');
                motivoTextarea.focus();
            }
        });
    }
    
    // ===== CERRAR MODALES CON ESC =====
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            cerrarModalRechazo();
            cerrarModalDetalle();
        }
    });
});