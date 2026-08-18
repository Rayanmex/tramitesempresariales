// ============================================
// MAIN.JS - Ventanilla Digital Tabasco
// Funcionalidad general del sitio
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    
    // ==========================================
    // 1. BOTÓN FLECHA HACIA ARRIBA
    // ==========================================
    const scrollButton = document.getElementById('scrollToTop');
    
    if (scrollButton) {
        // Mostrar/ocultar según scroll
        window.addEventListener('scroll', function() {
            const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
            
            if (scrollTop > 300) {
                scrollButton.style.opacity = '1';
                scrollButton.style.transform = 'scale(1)';
                scrollButton.style.pointerEvents = 'auto';
            } else {
                scrollButton.style.opacity = '0';
                scrollButton.style.transform = 'scale(0.8)';
                scrollButton.style.pointerEvents = 'none';
            }
        });
        
        // Scroll suave al inicio
        scrollButton.addEventListener('click', function() {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }
    
    // ==========================================
    // 2. DETENER ANIMACIONES DE PULSO DESPUÉS DE 10s
    // ==========================================
    setTimeout(function() {
        const pulseRings = document.querySelectorAll('.animate-ping');
        const pulses = document.querySelectorAll('.animate-pulse');
        
        pulseRings.forEach(el => {
            el.style.animation = 'none';
            el.style.opacity = '0';
        });
        
        pulses.forEach(el => {
            el.style.animation = 'none';
            el.style.opacity = '0';
        });
    }, 10000);
    
    // ==========================================
    // 3. NAVEGACIÓN CON ANCLAS
    // ==========================================
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            if (href === '#' || !href) return;
            
            const currentUrl = window.location.pathname;
            const isHome = currentUrl === '/' || currentUrl === '/inicio/';
            
            if (!isHome) {
                e.preventDefault();
                window.location.href = '/' + href;
                return;
            }
            
            const targetId = href;
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                e.preventDefault();
                
                const navbarHeight = document.querySelector('nav').offsetHeight;
                const targetPosition = targetElement.getBoundingClientRect().top + 
                                     window.pageYOffset - navbarHeight - 10;
                
                window.scrollTo({
                    top: targetPosition,
                    behavior: 'smooth'
                });
                
                history.pushState(null, null, targetId);
            }
        });
    });
    
    // Manejar hash al cargar
    if (window.location.hash) {
        setTimeout(function() {
            const targetId = window.location.hash;
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                const navbarHeight = document.querySelector('nav').offsetHeight;
                const targetPosition = targetElement.getBoundingClientRect().top + 
                                     window.pageYOffset - navbarHeight - 10;
                
                window.scrollTo({
                    top: targetPosition,
                    behavior: 'smooth'
                });
            }
        }, 300);
    }
    
    // ==========================================
    // 4. DESTACAR ENLACE ACTIVO AL HACER SCROLL
    // ==========================================
    const sections = document.querySelectorAll('section[id]');
    const menuLinks = document.querySelectorAll('nav a[href^="#"]:not(.dropdown-item)');
    
    window.addEventListener('scroll', function() {
        let current = '';
        const navbarHeight = document.querySelector('nav').offsetHeight;
        
        sections.forEach(section => {
            const sectionTop = section.offsetTop - navbarHeight - 100;
            const sectionBottom = sectionTop + section.offsetHeight;
            
            if (window.pageYOffset >= sectionTop && window.pageYOffset < sectionBottom) {
                current = section.getAttribute('id');
            }
        });
        
        menuLinks.forEach(link => {
            const href = link.getAttribute('href');
            if (href && href !== '#') {
                link.classList.remove('text-[#991547]', 'font-bold');
                link.classList.add('text-gray-700');
                
                if (href === '#' + current) {
                    link.classList.remove('text-gray-700');
                    link.classList.add('text-[#991547]', 'font-bold');
                }
            }
        });
    });
});