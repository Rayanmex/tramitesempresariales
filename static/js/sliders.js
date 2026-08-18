// ============================================
// SLIDERS.JS - Control de sliders/carruseles
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    
    // ==========================================
    // HERO SLIDER (Inicio)
    // ==========================================
    const heroSlides = document.querySelectorAll('.slide');
    const heroDots = document.querySelectorAll('.dot');
    let heroCurrent = 0;
    let heroInterval;

    function goToHeroSlide(index) {
        heroSlides.forEach(slide => {
            slide.classList.remove('opacity-100');
            slide.classList.add('opacity-0');
        });
        heroDots.forEach(dot => {
            dot.classList.remove('bg-white');
            dot.classList.add('bg-white/50');
        });

        heroSlides[index].classList.remove('opacity-0');
        heroSlides[index].classList.add('opacity-100');
        heroDots[index].classList.remove('bg-white/50');
        heroDots[index].classList.add('bg-white');

        heroCurrent = index;
    }

    function nextHeroSlide() {
        let next = (heroCurrent + 1) % heroSlides.length;
        goToHeroSlide(next);
    }

    function startHeroSlider() {
        heroInterval = setInterval(nextHeroSlide, 5000);
    }

    function stopHeroSlider() {
        clearInterval(heroInterval);
    }

    if (heroDots.length > 0) {
        heroDots.forEach((dot, index) => {
            dot.addEventListener('click', function() {
                stopHeroSlider();
                goToHeroSlide(index);
                startHeroSlider();
            });
        });

        const sliderContainer = document.querySelector('.slider-container');
        if (sliderContainer) {
            sliderContainer.addEventListener('mouseenter', stopHeroSlider);
            sliderContainer.addEventListener('mouseleave', startHeroSlider);
        }

        goToHeroSlide(0);
        startHeroSlider();
    }

    // ==========================================
    // VILLAHERMOSA 2030 SLIDER
    // ==========================================
    const vhSlider = document.getElementById('villahermosaSlider');
    if (vhSlider) {
        const vhSlides = vhSlider.querySelectorAll('.slide-item');
        const vhTotal = vhSlides.length;
        let vhCurrent = 0;
        let vhInterval;
        const vhIntervalTime = 3000;

        // Crear dots
        const vhDotsContainer = document.getElementById('dotsContainer2030');
        if (vhDotsContainer) {
            vhSlides.forEach((_, index) => {
                const dot = document.createElement('button');
                dot.className = `w-3 h-3 rounded-full transition-all duration-300 ${index === 0 ? 'bg-[#D4A555] w-6' : 'bg-white/50 hover:bg-white/80'}`;
                dot.dataset.index = index;
                dot.addEventListener('click', () => {
                    stopVhSlider();
                    goToVhSlide(index);
                    startVhSlider();
                });
                vhDotsContainer.appendChild(dot);
            });
        }

        const vhCounter = document.getElementById('slideCounter2030');
        const vhTotalSpan = document.getElementById('totalSlides2030');
        if (vhTotalSpan) vhTotalSpan.textContent = vhTotal;

        const vhProgress = document.getElementById('progressBar2030');

        function goToVhSlide(index) {
            if (index < 0) index = vhTotal - 1;
            if (index >= vhTotal) index = 0;

            vhSlides.forEach(slide => {
                slide.classList.remove('opacity-100');
                slide.classList.add('opacity-0');
            });

            vhSlides[index].classList.remove('opacity-0');
            vhSlides[index].classList.add('opacity-100');

            const dots = vhDotsContainer?.querySelectorAll('button') || [];
            dots.forEach((dot, i) => {
                if (i === index) {
                    dot.className = 'w-6 h-3 rounded-full bg-[#D4A555] transition-all duration-300';
                } else {
                    dot.className = 'w-3 h-3 rounded-full bg-white/50 hover:bg-white/80 transition-all duration-300';
                }
            });

            if (vhCounter) vhCounter.textContent = index + 1;
            if (vhProgress) {
                vhProgress.style.width = ((index + 1) / vhTotal * 100) + '%';
            }

            vhCurrent = index;
        }

        function nextVhSlide() { goToVhSlide(vhCurrent + 1); }
        function prevVhSlide() { goToVhSlide(vhCurrent - 1); }
        function startVhSlider() { stopVhSlider(); vhInterval = setInterval(nextVhSlide, vhIntervalTime); }
        function stopVhSlider() { if (vhInterval) { clearInterval(vhInterval); vhInterval = null; } }

        const vhPrev = document.getElementById('prevSlide2030');
        const vhNext = document.getElementById('nextSlide2030');
        if (vhPrev) vhPrev.addEventListener('click', () => { stopVhSlider(); prevVhSlide(); startVhSlider(); });
        if (vhNext) vhNext.addEventListener('click', () => { stopVhSlider(); nextVhSlide(); startVhSlider(); });

        const vhContainer = vhSlider.closest('.rounded-3xl.overflow-hidden.shadow-2xl');
        if (vhContainer) {
            vhContainer.addEventListener('mouseenter', stopVhSlider);
            vhContainer.addEventListener('mouseleave', startVhSlider);
        }

        goToVhSlide(0);

        // Intersection Observer para iniciar solo cuando es visible
        let vhStarted = false;
        const vhObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !vhStarted) {
                    startVhSlider();
                    vhStarted = true;
                }
            });
        }, { threshold: 0.4 });
        vhObserver.observe(vhSlider);
    }

    // ==========================================
    // FERIA TABASCO SLIDER
    // ==========================================
    const feriaSlider = document.getElementById('feriaSlider');
    if (feriaSlider) {
        const feriaSlides = feriaSlider.querySelectorAll('.slide-feria');
        const feriaTotal = feriaSlides.length;
        let feriaCurrent = 0;
        let feriaInterval;
        const feriaIntervalTime = 2500;

        const feriaDotsContainer = document.getElementById('dotsContainerFeria');
        if (feriaDotsContainer) {
            feriaSlides.forEach((_, index) => {
                const dot = document.createElement('button');
                dot.className = `w-3 h-3 rounded-full transition-all duration-300 ${index === 0 ? 'bg-[#D4A555] w-6' : 'bg-white/50 hover:bg-white/80'}`;
                dot.dataset.index = index;
                dot.addEventListener('click', () => {
                    stopFeriaSlider();
                    goToFeriaSlide(index);
                    startFeriaSlider();
                });
                feriaDotsContainer.appendChild(dot);
            });
        }

        const feriaCounter = document.getElementById('slideCounterFeria');
        const feriaTotalSpan = document.getElementById('totalSlidesFeria');
        if (feriaTotalSpan) feriaTotalSpan.textContent = feriaTotal;

        const feriaProgress = document.getElementById('progressBarFeria');

        function goToFeriaSlide(index) {
            if (index < 0) index = feriaTotal - 1;
            if (index >= feriaTotal) index = 0;

            feriaSlides.forEach(slide => {
                slide.classList.remove('opacity-100');
                slide.classList.add('opacity-0');
            });

            feriaSlides[index].classList.remove('opacity-0');
            feriaSlides[index].classList.add('opacity-100');

            const dots = feriaDotsContainer?.querySelectorAll('button') || [];
            dots.forEach((dot, i) => {
                if (i === index) {
                    dot.className = 'w-6 h-3 rounded-full bg-[#D4A555] transition-all duration-300';
                } else {
                    dot.className = 'w-3 h-3 rounded-full bg-white/50 hover:bg-white/80 transition-all duration-300';
                }
            });

            if (feriaCounter) feriaCounter.textContent = index + 1;
            if (feriaProgress) {
                feriaProgress.style.width = ((index + 1) / feriaTotal * 100) + '%';
            }

            feriaCurrent = index;
        }

        function nextFeriaSlide() { goToFeriaSlide(feriaCurrent + 1); }
        function prevFeriaSlide() { goToFeriaSlide(feriaCurrent - 1); }
        function startFeriaSlider() { stopFeriaSlider(); feriaInterval = setInterval(nextFeriaSlide, feriaIntervalTime); }
        function stopFeriaSlider() { if (feriaInterval) { clearInterval(feriaInterval); feriaInterval = null; } }

        const feriaPrev = document.getElementById('prevSlideFeria');
        const feriaNext = document.getElementById('nextSlideFeria');
        if (feriaPrev) feriaPrev.addEventListener('click', () => { stopFeriaSlider(); prevFeriaSlide(); startFeriaSlider(); });
        if (feriaNext) feriaNext.addEventListener('click', () => { stopFeriaSlider(); nextFeriaSlide(); startFeriaSlider(); });

        const feriaContainer = feriaSlider.closest('.rounded-3xl.overflow-hidden.shadow-2xl');
        if (feriaContainer) {
            feriaContainer.addEventListener('mouseenter', stopFeriaSlider);
            feriaContainer.addEventListener('mouseleave', startFeriaSlider);
        }

        goToFeriaSlide(0);
        startFeriaSlider();
    }
});