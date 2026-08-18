// ============================================
// FORMULARIO - JAVASCRIPT
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    
    // ========== 1. SLIDER DE PORCENTAJE ==========
    const sliderInput = document.getElementById('porcentaje_slider');
    const hiddenInput = document.getElementById('id_porcentaje_inversion_extranjera');
    const display = document.getElementById('porcentaje_display');
    
    if (sliderInput && hiddenInput) {
        // Inicializar
        const initialValue = parseInt(hiddenInput.value) || 0;
        sliderInput.value = initialValue;
        if (display) {
            display.textContent = initialValue + '%';
        }
        updateSliderBackground(sliderInput, initialValue);
        
        // Evento del slider
        sliderInput.addEventListener('input', function() {
            const value = this.value;
            hiddenInput.value = value;
            if (display) {
                display.textContent = value + '%';
            }
            updateSliderBackground(this, value);
        });
    }
    
    function updateSliderBackground(slider, value) {
        const percentage = (value / 100) * 100;
        slider.style.background = `linear-gradient(to right, #991547 0%, #991547 ${percentage}%, #e5e7eb ${percentage}%, #e5e7eb 100%)`;
    }
    
    // ========== 2. HORARIOS ==========
    const diasSemana = [
        { key: 'lunes', label: 'Lunes' },
        { key: 'martes', label: 'Martes' },
        { key: 'miercoles', label: 'Miércoles' },
        { key: 'jueves', label: 'Jueves' },
        { key: 'viernes', label: 'Viernes' },
        { key: 'sabado', label: 'Sábado' },
        { key: 'domingo', label: 'Domingo' }
    ];
    
    // Datos iniciales de horarios
    let horariosData = {};
    try {
        const horariosInput = document.getElementById('id_horarios_especificos');
        if (horariosInput && horariosInput.value) {
            horariosData = JSON.parse(horariosInput.value);
        }
    } catch(e) {
        horariosData = {};
    }
    
    // Crear contenedor de horarios
    const horariosContainer = document.getElementById('horarios-especificos-container');
    if (horariosContainer) {
        horariosContainer.innerHTML = ''; // Limpiar contenido previo
        
        diasSemana.forEach(dia => {
            const diaData = horariosData[dia.key] || { apertura: '', cierre: '', activo: false };
            const row = document.createElement('div');
            row.className = 'dia-row';
            row.innerHTML = `
                <div class="dia-nombre">${dia.label}</div>
                <div class="toggle-dia">
                    <input type="checkbox" id="dia_${dia.key}_activo" 
                           ${diaData.activo ? 'checked' : ''}>
                    <span>${diaData.activo ? 'Abierto' : 'Cerrado'}</span>
                </div>
                <div class="horario-inputs">
                    <input type="time" id="dia_${dia.key}_apertura" 
                           value="${diaData.apertura || ''}" 
                           ${!diaData.activo ? 'disabled' : ''}
                           placeholder="Apertura">
                    <span>a</span>
                    <input type="time" id="dia_${dia.key}_cierre" 
                           value="${diaData.cierre || ''}" 
                           ${!diaData.activo ? 'disabled' : ''}
                           placeholder="Cierre">
                </div>
            `;
            horariosContainer.appendChild(row);
            
            // Eventos para habilitar/deshabilitar
            const checkbox = row.querySelector(`#dia_${dia.key}_activo`);
            const apertura = row.querySelector(`#dia_${dia.key}_apertura`);
            const cierre = row.querySelector(`#dia_${dia.key}_cierre`);
            const label = row.querySelector('.toggle-dia span');
            
            checkbox.addEventListener('change', function() {
                const isActive = this.checked;
                apertura.disabled = !isActive;
                cierre.disabled = !isActive;
                label.textContent = isActive ? 'Abierto' : 'Cerrado';
                if (!isActive) {
                    apertura.value = '';
                    cierre.value = '';
                }
                actualizarHorariosJSON();
            });
            
            apertura.addEventListener('change', actualizarHorariosJSON);
            cierre.addEventListener('change', actualizarHorariosJSON);
        });
    }
    
    function actualizarHorariosJSON() {
        const horarios = {};
        diasSemana.forEach(dia => {
            const checkbox = document.getElementById(`dia_${dia.key}_activo`);
            const apertura = document.getElementById(`dia_${dia.key}_apertura`);
            const cierre = document.getElementById(`dia_${dia.key}_cierre`);
            
            if (checkbox && checkbox.checked) {
                horarios[dia.key] = {
                    apertura: apertura ? apertura.value : '',
                    cierre: cierre ? cierre.value : '',
                    activo: true
                };
            } else {
                horarios[dia.key] = {
                    apertura: '',
                    cierre: '',
                    activo: false
                };
            }
        });
        
        const horariosInput = document.getElementById('id_horarios_especificos');
        if (horariosInput) {
            horariosInput.value = JSON.stringify(horarios);
        }
    }
    
    // ========== 3. MAPA DE DEPENDENCIAS ==========
    const dependencias = {
        'inversion_extranjera': ['porcentaje_inversion_extranjera'],
        'tiene_espacio_fisico': ['superficie', 'aforo'],
        'horario_unico': ['horario_apertura', 'horario_cierre', 'horarios_especificos'],
        'requiere_construccion': [
            'requiere_remodelacion', 'modificaciones', 'es_obra_nueva',
            'licencia_uso_suelo', 'multiple_predios', 'desequilibrio_ecologico',
            'zona_federal', 'zona_arqueologica', 'centro_historico',
            'afecta_transito', 'afecta_social_urbano', 'requiere_poda_tala'
        ],
        'tiene_personal': ['num_empleados', 'alta_imss', 'alta_fonacot'],
        'ya_operando': ['registro_estatal_contribuyentes', 'programa_proteccion_civil'],
        'venta_bebidas_alcoholicas': ['tipo_venta_alcohol'],
        'genera_residuos': ['residuos_alimentos'],
        'requiere_anuncios': ['tipo_anuncios', 'tipo_anuncio_temporal'],
        'genera_emisiones': ['co2_25000', 'residuos_10ton']
    };
    
    function toggleCampos() {
        Object.keys(dependencias).forEach(function(padre) {
            const padreInput = document.querySelector(`input[name="${padre}"]:checked`);
            const valor = padreInput ? padreInput.value : '';
            
            dependencias[padre].forEach(function(hijo) {
                const wrapper = document.getElementById(`wrapper-${hijo}`);
                if (wrapper) {
                    if (valor === 'si') {
                        wrapper.style.display = 'block';
                        wrapper.classList.add('visible');
                    } else {
                        wrapper.style.display = 'none';
                        wrapper.classList.remove('visible');
                    }
                }
            });
        });
        
        // Mostrar/ocultar slider de porcentaje
        const inversionInput = document.querySelector('input[name="inversion_extranjera"]:checked');
        const sliderWrapper = document.getElementById('wrapper-porcentaje_inversion_extranjera');
        if (sliderWrapper) {
            if (inversionInput && inversionInput.value === 'si') {
                sliderWrapper.style.display = 'block';
                sliderWrapper.classList.add('visible');
            } else {
                sliderWrapper.style.display = 'none';
                sliderWrapper.classList.remove('visible');
                // Resetear slider a 0
                if (sliderInput) {
                    sliderInput.value = 0;
                    if (hiddenInput) hiddenInput.value = 0;
                    if (display) display.textContent = '0%';
                    updateSliderBackground(sliderInput, 0);
                }
            }
        }
        
        // Mostrar/ocultar horarios específicos
        const horarioInput = document.querySelector('input[name="horario_unico"]:checked');
        const horariosEspecificosWrapper = document.getElementById('wrapper-horarios_especificos');
        if (horariosEspecificosWrapper) {
            if (horarioInput && horarioInput.value === 'no') {
                horariosEspecificosWrapper.style.display = 'block';
                horariosEspecificosWrapper.classList.add('visible');
            } else {
                horariosEspecificosWrapper.style.display = 'none';
                horariosEspecificosWrapper.classList.remove('visible');
            }
        }
    }
    
    // ========== 4. EVENTOS ==========
    document.querySelectorAll('input[type="radio"]').forEach(function(radio) {
        radio.addEventListener('change', function() {
            toggleCampos();
        });
    });
    
    // ========== 5. EJECUTAR AL CARGAR ==========
    toggleCampos();
});