// ============================================
// CITAS - JAVASCRIPT
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    // ============================================================
    // VARIABLES
    // ============================================================
    const hoy = new Date();
    let fechaSeleccionada = null;
    let horaSeleccionada = null;
    let horariosDisponibles = [];
    let citasOcupadas = [];
    
    const calendarioGrid = document.getElementById('calendarioGrid');
    const horariosGrid = document.getElementById('horariosGrid');
    const fechaHidden = document.getElementById('id_fecha_hidden');
    const horaHidden = document.getElementById('id_hora_hidden');
    const btnAgendar = document.getElementById('btnAgendar');
    const form = document.getElementById('formCita');
    
    // ============================================================
    // GENERAR CALENDARIO
    // ============================================================
    function generarCalendario() {
        const year = hoy.getFullYear();
        const month = hoy.getMonth();
        const firstDay = new Date(year, month, 1).getDay();
        const daysInMonth = new Date(year, month + 1, 0).getDate();
        const today = hoy.getDate();
        
        const diasSemana = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'];
        
        let html = '';
        
        diasSemana.forEach(d => {
            html += `<div class="calendario-header">${d}</div>`;
        });
        
        for (let i = 0; i < firstDay; i++) {
            html += `<div class="calendario-dia disabled"></div>`;
        }
        
        for (let i = 1; i <= daysInMonth; i++) {
            const fecha = new Date(year, month, i);
            const diaSemana = fecha.getDay();
            const esFinDeSemana = diaSemana === 0 || diaSemana === 6;
            const esHoy = i === today && month === hoy.getMonth() && year === hoy.getFullYear();
            const esPasado = fecha < new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate());
            
            let clases = 'calendario-dia';
            if (esFinDeSemana || esPasado) clases += ' disabled';
            if (esHoy) clases += ' today';
            
            html += `
                <div class="${clases}" data-dia="${i}" data-mes="${month}" data-year="${year}" onclick="seleccionarDia(${i}, ${month}, ${year})">
                    <span class="dia-numero">${i}</span>
                    <span class="dia-nombre">${esFinDeSemana ? '🔒' : '✅'}</span>
                </div>
            `;
        }
        
        calendarioGrid.innerHTML = html;
    }
    
    // ============================================================
    // SELECCIONAR DÍA
    // ============================================================
    window.seleccionarDia = function(dia, mes, year) {
        const fecha = new Date(year, mes, dia);
        const diaSemana = fecha.getDay();
        const esFinDeSemana = diaSemana === 0 || diaSemana === 6;
        
        if (esFinDeSemana) {
            alert('❌ Los fines de semana no están disponibles. Selecciona un día de lunes a viernes.');
            return;
        }
        
        document.querySelectorAll('.calendario-dia.selected').forEach(el => el.classList.remove('selected'));
        
        const selector = `.calendario-dia[data-dia="${dia}"][data-mes="${mes}"][data-year="${year}"]`;
        const diaElement = document.querySelector(selector);
        if (diaElement) diaElement.classList.add('selected');
        
        const fechaStr = `${year}-${String(mes + 1).padStart(2, '0')}-${String(dia).padStart(2, '0')}`;
        fechaHidden.value = fechaStr;
        
        cargarHorarios(fechaStr);
    };
    
    // ============================================================
    // CARGAR HORARIOS (DESDE LA API)
    // ============================================================
    function cargarHorarios(fechaStr) {
        const horariosGrid = document.getElementById('horariosGrid');
        horariosGrid.innerHTML = '<div class="text-gray-400 text-sm">Cargando horarios...</div>';
        
        // Limpiar hora seleccionada
        horaSeleccionada = null;
        horaHidden.value = '';
        btnAgendar.disabled = true;
        
        // Primero obtener los horarios disponibles
        fetch(`/citas/api/horarios-disponibles/?fecha=${fechaStr}`)
            .then(response => {
                if (!response.ok) throw new Error('Error al cargar horarios');
                return response.json();
            })
            .then(data => {
                if (!data.success || !data.horarios || data.horarios.length === 0) {
                    horariosGrid.innerHTML = '<div class="text-gray-400 text-sm">No hay horarios disponibles para esta fecha</div>';
                    return;
                }
                
                // Luego obtener las horas ocupadas
                return fetch(`/citas/api/horas-ocupadas/?fecha=${fechaStr}`)
                    .then(response => response.json())
                    .then(ocupadasData => {
                        const horasOcupadas = ocupadasData.horas_ocupadas || [];
                        const horarios = data.horarios || [];
                        
                        let html = '';
                        horarios.forEach(hora => {
                            const estaOcupada = horasOcupadas.includes(hora);
                            let clases = 'horario-btn';
                            if (estaOcupada) {
                                clases += ' ocupado';
                            } else {
                                clases += ' disponible';
                            }
                            
                            html += `
                                <div class="${clases}" data-hora="${hora}" onclick="seleccionarHora('${hora}', ${estaOcupada})">
                                    ${hora}
                                    <span class="estado-icono">${estaOcupada ? '❌ Ocupado' : '✅ Disponible'}</span>
                                </div>
                            `;
                        });
                        
                        horariosGrid.innerHTML = html;
                    });
            })
            .catch(error => {
                console.error('Error:', error);
                horariosGrid.innerHTML = '<div class="text-red-500 text-sm">Error al cargar horarios. Intenta de nuevo.</div>';
            });
    }
    
    // ============================================================
    // SELECCIONAR HORA
    // ============================================================
    window.seleccionarHora = function(hora, ocupada) {
        if (ocupada) {
            alert('❌ Esta hora ya está ocupada. Selecciona otra disponible.');
            return;
        }
        
        document.querySelectorAll('.horario-btn.selected').forEach(el => el.classList.remove('selected'));
        
        const selector = `.horario-btn[data-hora="${hora}"]`;
        const horaElement = document.querySelector(selector);
        if (horaElement) horaElement.classList.add('selected');
        
        horaHidden.value = hora;
        horaSeleccionada = hora;
        
        btnAgendar.disabled = false;
    };
    
    // ============================================================
    // VALIDAR AL ENVIAR
    // ============================================================
    if (form) {
        form.addEventListener('submit', function(e) {
            if (!fechaHidden.value) {
                e.preventDefault();
                alert('❌ Selecciona una fecha para tu cita.');
                return false;
            }
            if (!horaHidden.value) {
                e.preventDefault();
                alert('❌ Selecciona una hora para tu cita.');
                return false;
            }
            return true;
        });
    }
    
    // ============================================================
    // INICIALIZAR
    // ============================================================
    generarCalendario();
});