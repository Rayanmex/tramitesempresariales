// Sistema de traducciones multi-idioma
const i18n = {
    currentLang: 'es',
    translations: {
        es: {
            // Navbar
            'nav_inicio': 'Inicio',
            'nav_ventajas': 'Ventajas',
            'nav_sectores': 'Sectores',
            'nav_municipios': 'Municipios',
            'nav_invertir': 'Invertir',
            'btn_mi_empresa': 'Mi Empresa',
            
            // Footer
            'footer_titulo': 'Ventanilla Digital',
            'footer_descripcion': 'Simplificando trámites para inversionistas en Tabasco',
            'footer_contacto': 'Contacto',
            'footer_enlaces': 'Enlaces',
            'footer_terminos': 'Términos y condiciones',
            'footer_privacidad': 'Privacidad',
            'footer_ayuda': 'Ayuda',
            'footer_siguenos': 'Síguenos',
            'footer_copyright': 'Ventanilla Digital Estatal de Inversiones - Gobierno de Tabasco',
            
            // Hero section
            'hero_badge': '📊 29 proyectos estratégicos | 10,335 millones USD en inversión potencial',
            'hero_title': 'Invierte en',
            'hero_subtitle': 'Tabasco 2025',
            'hero_moment': 'El momento es ahora',
            'hero_btn_oportunidades': 'Explorar Oportunidades',
            'hero_btn_dossier': 'Descargar Dossier de Inversión',
            
            // Stats
            'stat_poblacion': 'Población Total (2020)',
            'stat_pea': 'Población Económicamente Activa',
            'stat_ied': 'IED (Millones USD)',
            'stat_inversion': 'Inversión Potencial (Millones USD)',
            
            // Indicadores
            'indicadores_title': 'Indicadores Económicos 202',
            'indicadores_subtitle': 'Datos actualizados de fuentes oficiales: DataMéxico y Portal Tabasco',
            'mercado_laboral': 'Mercado Laboral',
            'tasa_desempleo': 'Tasa de Desempleo',
            'poblacion_ocupada': 'Población Ocupada',
            'informalidad': 'Informalidad Laboral',
            'empleos_potenciales': 'Empleos Potenciales',
            'comercio_exterior': 'Comercio Exterior',
            'exportaciones': 'Exportaciones 2024',
            'exportaciones_acumuladas': 'Exportaciones Acumuladas',
            'importaciones_acumuladas': 'Importaciones Acumuladas',
            'sector_primario': 'Sector Primario',
            'inversion_titulo': 'Inversión',
            'proyectos_estrategicos': 'Proyectos Estratégicos',
            
            // Ventajas competitivas
            'ventajas_title': 'Ventajas Competitivas',
            'ventajas_subtitle': 'Datos duros respaldados por fuentes oficiales',
            'talento_humano': 'Talento Humano',
            'crecimiento': 'Crecimiento',
            'proyectos': 'Proyectos',
            'inversion_pipeline': 'Inversión',
            
            // Sección de empresas
            'empresas_title': 'Empresas que ya eligieron Tabasco',
            'empresas_subtitle': 'y más de 70 centros de distribución en todo el estado',
            
            // Mapa
            'mapa_title': 'Municipios con Incentivos Fiscales',
            'mapa_subtitle': 'Descubre oportunidades específicas por región',
            'buscar_municipio': 'Buscar municipio',
            
            // Call to action final
            'cta_title': '¿Listo para invertir en Tabasco?',
            'cta_descripcion': 'Descarga el «Reporte de Oportunidades de Inversión Tabasco 2025» con los 29 proyectos estratégicos, contactos directos y análisis de mercado.',
            'cta_email_placeholder': 'Tu correo electrónico corporativo',
            'cta_btn_descargar': 'Descargar Dossier',
            'cta_nota': '*Recibirás el PDF inmediatamente y noticias del sector'
        },
        en: {
            // Navbar
            'nav_inicio': 'Home',
            'nav_ventajas': 'Advantages',
            'nav_sectores': 'Sectors',
            'nav_municipios': 'Municipalities',
            'nav_invertir': 'Invest',
            'btn_mi_empresa': 'My Company',
            
            // Footer
            'footer_titulo': 'Digital Window',
            'footer_descripcion': 'Simplifying procedures for investors in Tabasco',
            'footer_contacto': 'Contact',
            'footer_enlaces': 'Links',
            'footer_terminos': 'Terms and Conditions',
            'footer_privacidad': 'Privacy',
            'footer_ayuda': 'Help',
            'footer_siguenos': 'Follow us',
            'footer_copyright': 'State Digital Investment Window - Government of Tabasco',
            
            // Hero section
            'hero_badge': '📊 29 strategic projects | 10,335 million USD in potential investment',
            'hero_title': 'Invest in',
            'hero_subtitle': 'Tabasco 2025',
            'hero_moment': 'The moment is now',
            'hero_btn_oportunidades': 'Explore Opportunities',
            'hero_btn_dossier': 'Download Investment Dossier',
            
            // Stats
            'stat_poblacion': 'Total Population (2020)',
            'stat_pea': 'Economically Active Population',
            'stat_ied': 'FDI (Million USD)',
            'stat_inversion': 'Potential Investment (Million USD)',
            
            // Indicadores
            'indicadores_title': 'Economic Indicators 2025',
            'indicadores_subtitle': 'Updated data from official sources: DataMéxico and Tabasco Portal',
            'mercado_laboral': 'Labor Market',
            'tasa_desempleo': 'Unemployment Rate',
            'poblacion_ocupada': 'Employed Population',
            'informalidad': 'Labor Informality',
            'empleos_potenciales': 'Potential Jobs',
            'comercio_exterior': 'Foreign Trade',
            'exportaciones': 'Exports 2024',
            'exportaciones_acumuladas': 'Accumulated Exports',
            'importaciones_acumuladas': 'Accumulated Imports',
            'sector_primario': 'Primary Sector',
            'inversion_titulo': 'Investment',
            'proyectos_estrategicos': 'Strategic Projects',
            
            // Ventajas competitivas
            'ventajas_title': 'Competitive Advantages',
            'ventajas_subtitle': 'Hard data backed by official sources',
            'talento_humano': 'Human Talent',
            'crecimiento': 'Growth',
            'proyectos': 'Projects',
            'inversion_pipeline': 'Investment',
            
            // Sección de empresas
            'empresas_title': 'Companies that already chose Tabasco',
            'empresas_subtitle': 'and more than 70 distribution centers throughout the state',
            
            // Mapa
            'mapa_title': 'Municipalities with Tax Incentives',
            'mapa_subtitle': 'Discover specific opportunities by region',
            'buscar_municipio': 'Search municipality',
            
            // Call to action final
            'cta_title': 'Ready to invest in Tabasco?',
            'cta_descripcion': 'Download the "Tabasco 2025 Investment Opportunities Report" with 29 strategic projects, direct contacts and market analysis.',
            'cta_email_placeholder': 'Your corporate email address',
            'cta_btn_descargar': 'Download Dossier',
            'cta_nota': '*You will receive the PDF immediately and sector news'
        }
    },
    
    init: function() {
        // Cargar idioma guardado o usar español por defecto
        this.currentLang = localStorage.getItem('language') || 'es';
        this.translatePage();
    },
    
    setLanguage: function(lang) {
        if (this.translations[lang]) {
            this.currentLang = lang;
            localStorage.setItem('language', lang);
            this.translatePage();
            return true;
        }
        return false;
    },
    
    translatePage: function() {
        // Traducir todos los elementos con atributo data-i18n
        document.querySelectorAll('[data-i18n]').forEach(element => {
            const key = element.getAttribute('data-i18n');
            if (this.translations[this.currentLang][key]) {
                // Si el elemento es input, traducir placeholder
                if (element.tagName === 'INPUT' && element.hasAttribute('placeholder')) {
                    element.placeholder = this.translations[this.currentLang][key];
                } else {
                    element.innerHTML = this.translations[this.currentLang][key];
                }
            }
        });
        
        // Traducir placeholders de inputs específicos
        document.querySelectorAll('input[data-i18n-placeholder]').forEach(element => {
            const key = element.getAttribute('data-i18n-placeholder');
            if (this.translations[this.currentLang][key]) {
                element.placeholder = this.translations[this.currentLang][key];
            }
        });
        
        // Actualizar el selector de idioma
        const langSelect = document.getElementById('language-select');
        if (langSelect) {
            langSelect.value = this.currentLang;
        }
    }
};

// Inicializar al cargar la página
document.addEventListener('DOMContentLoaded', function() {
    i18n.init();
    
    // Configurar selector de idioma
    const langSelect = document.getElementById('language-select');
    if (langSelect) {
        langSelect.addEventListener('change', function(e) {
            i18n.setLanguage(e.target.value);
        });
    }
});