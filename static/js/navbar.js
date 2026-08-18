document.addEventListener('DOMContentLoaded', function() {
    // ===== DROPDOWNS POR CLICK =====
    document.querySelectorAll('.dropdown-toggle').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const parent = this.closest('.dropdown-group');
            const menu = parent.querySelector('.dropdown-menu');
            const icon = this.querySelector('.fa-chevron-down');
            
            // Cerrar otros dropdowns
            document.querySelectorAll('.dropdown-group').forEach(group => {
                if (group !== parent) {
                    const otherMenu = group.querySelector('.dropdown-menu');
                    const otherIcon = group.querySelector('.fa-chevron-down');
                    if (otherMenu) {
                        otherMenu.classList.add('hidden');
                        otherMenu.style.display = 'none';
                    }
                    if (otherIcon) {
                        otherIcon.style.transform = 'rotate(0deg)';
                    }
                }
            });
            
            // Toggle este dropdown
            if (menu.classList.contains('hidden')) {
                menu.classList.remove('hidden');
                menu.style.display = 'block';
                if (icon) {
                    icon.style.transform = 'rotate(180deg)';
                }
            } else {
                menu.classList.add('hidden');
                menu.style.display = 'none';
                if (icon) {
                    icon.style.transform = 'rotate(0deg)';
                }
            }
        });
    });
    
    // ===== CERRAR AL HACER CLICK FUERA =====
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.dropdown-group')) {
            document.querySelectorAll('.dropdown-group .dropdown-menu').forEach(menu => {
                menu.classList.add('hidden');
                menu.style.display = 'none';
            });
            document.querySelectorAll('.dropdown-group .fa-chevron-down').forEach(icon => {
                icon.style.transform = 'rotate(0deg)';
            });
        }
    });
    
    // ===== MENÚ MÓVIL =====
    const menuToggle = document.getElementById('menuToggle');
    const mobileMenu = document.getElementById('mobileMenu');
    const mobileOverlay = document.getElementById('mobileOverlay');
    const closeMenu = document.getElementById('closeMenu');
    
    if (menuToggle && mobileMenu && mobileOverlay) {
        function abrirMenu() {
            mobileMenu.classList.add('open');
            mobileOverlay.classList.add('open');
            document.body.style.overflow = 'hidden';
        }
        
        function cerrarMenu() {
            mobileMenu.classList.remove('open');
            mobileOverlay.classList.remove('open');
            document.body.style.overflow = '';
        }
        
        menuToggle.addEventListener('click', abrirMenu);
        
        if (closeMenu) {
            closeMenu.addEventListener('click', cerrarMenu);
        }
        
        mobileOverlay.addEventListener('click', cerrarMenu);
        
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                cerrarMenu();
            }
        });
    }
    
    // ===== SUBMENÚS MÓVILES =====
    document.querySelectorAll('.mobile-submenu-toggle').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            
            const submenu = this.nextElementSibling;
            const icon = this.querySelector('.fa-chevron-right');
            
            if (submenu) {
                submenu.classList.toggle('open');
                
                if (icon) {
                    icon.style.transform = submenu.classList.contains('open') ? 'rotate(90deg)' : 'rotate(0deg)';
                }
            }
        });
    });
});