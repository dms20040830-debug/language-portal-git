(() => {
  'use strict';

  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const header = document.querySelector('[data-header]');
  const nav = document.querySelector('[data-nav]');
  const navToggle = document.querySelector('[data-nav-toggle]');
  const navLabel = document.querySelector('[data-nav-label]');

  function setNavOpen(open, returnFocus = false) {
    if (!nav || !navToggle) return;
    nav.classList.toggle('is-open', open);
    navToggle.setAttribute('aria-expanded', String(open));
    if (navLabel) navLabel.textContent = open ? 'Закрыть меню' : 'Открыть меню';
    if (!open && returnFocus) navToggle.focus();
  }

  if (nav && navToggle) {
    navToggle.addEventListener('click', () => {
      setNavOpen(!nav.classList.contains('is-open'));
    });

    nav.addEventListener('click', (event) => {
      if (event.target.closest('a')) setNavOpen(false);
    });

    document.addEventListener('click', (event) => {
      if (!nav.classList.contains('is-open')) return;
      if (!event.target.closest('[data-nav]') && !event.target.closest('[data-nav-toggle]')) {
        setNavOpen(false);
      }
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && nav.classList.contains('is-open')) {
        setNavOpen(false, true);
      }
    });

    const desktopQuery = window.matchMedia('(min-width: 981px)');
    const onDesktopChange = (event) => {
      if (event.matches) setNavOpen(false);
    };
    if (desktopQuery.addEventListener) {
      desktopQuery.addEventListener('change', onDesktopChange);
    } else {
      desktopQuery.addListener(onDesktopChange);
    }
  }

  if (header) {
    const updateHeader = () => header.classList.toggle('is-scrolled', window.scrollY > 12);
    updateHeader();
    window.addEventListener('scroll', updateHeader, { passive: true });
  }

  // Мягкое появление секций при прокрутке.
  const revealItems = [...document.querySelectorAll('.reveal')];
  if (revealItems.length) {
    if ('IntersectionObserver' in window && !prefersReducedMotion.matches) {
      const observer = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          });
        },
        { rootMargin: '0px 0px -8% 0px', threshold: 0.08 },
      );
      revealItems.forEach((item) => observer.observe(item));
    } else {
      revealItems.forEach((item) => item.classList.add('is-visible'));
    }
  }

  // Слайдер отзывов: ручное управление, автопрокрутка и пауза.
  function initReviewSlider() {
    const slider = document.querySelector('[data-slider]');
    if (!slider) return;

    const track = slider.querySelector('[data-slider-track]');
    const slides = [...slider.querySelectorAll('[data-slide]')];
    const prevButton = slider.querySelector('[data-slider-prev]');
    const nextButton = slider.querySelector('[data-slider-next]');
    const dotsRoot = slider.querySelector('[data-slider-dots]');
    const counter = slider.querySelector('[data-slider-counter]');
    const pauseButton = slider.querySelector('[data-slider-pause]');

    if (!track || slides.length === 0) return;

    const AUTOPLAY_DELAY = 7000;
    let current = 0;
    let timer = null;
    let autoPlay = !prefersReducedMotion.matches && slides.length > 1;
    let pointerInside = false;
    let focusInside = false;

    const dots = slides.map((_, index) => {
      const dot = document.createElement('button');
      dot.type = 'button';
      dot.className = 'slider__dot';
      dot.setAttribute('aria-label', `Открыть отзыв ${index + 1} из ${slides.length}`);
      dot.addEventListener('click', () => {
        goTo(index);
        schedule();
      });
      dotsRoot?.appendChild(dot);
      return dot;
    });

    function reflectState() {
      slides.forEach((slide, index) => {
        const active = index === current;
        slide.classList.toggle('is-active', active);
        slide.setAttribute('aria-hidden', String(!active));
        if ('inert' in slide) slide.inert = !active;
      });
      dots.forEach((dot, index) => {
        dot.classList.toggle('is-active', index === current);
        dot.setAttribute('aria-current', index === current ? 'true' : 'false');
      });
      if (counter) counter.textContent = `${String(current + 1).padStart(2, '0')} / ${String(slides.length).padStart(2, '0')}`;
      if (pauseButton) {
        pauseButton.classList.toggle('is-paused', !autoPlay);
        pauseButton.setAttribute('aria-label', autoPlay ? 'Приостановить автопрокрутку' : 'Запустить автопрокрутку');
        pauseButton.title = autoPlay ? 'Пауза' : 'Запустить';
      }
    }

    function goTo(index) {
      if (slides.length < 1) return;
      current = (index + slides.length) % slides.length;
      track.style.transform = `translate3d(-${current * 100}%, 0, 0)`;
      reflectState();
    }

    function clearTimer() {
      if (timer) {
        window.clearInterval(timer);
        timer = null;
      }
    }

    function canAutoPlay() {
      return autoPlay && slides.length > 1 && !pointerInside && !focusInside && !document.hidden;
    }

    function schedule() {
      clearTimer();
      if (!canAutoPlay()) return;
      timer = window.setInterval(() => {
        if (!canAutoPlay()) {
          clearTimer();
          return;
        }
        goTo(current + 1);
      }, AUTOPLAY_DELAY);
    }

    prevButton?.addEventListener('click', () => {
      goTo(current - 1);
      schedule();
    });
    nextButton?.addEventListener('click', () => {
      goTo(current + 1);
      schedule();
    });
    pauseButton?.addEventListener('click', () => {
      autoPlay = !autoPlay;
      if (autoPlay) {
        // Пользователь явно запустил автопрокрутку кнопкой.
        pointerInside = false;
        focusInside = false;
      }
      reflectState();
      schedule();
    });

    slider.addEventListener('pointerenter', () => {
      pointerInside = true;
      schedule();
    });
    slider.addEventListener('pointerleave', () => {
      pointerInside = false;
      schedule();
    });
    slider.addEventListener('focusin', () => {
      focusInside = true;
      schedule();
    });
    slider.addEventListener('focusout', (event) => {
      if (!slider.contains(event.relatedTarget)) {
        focusInside = false;
        schedule();
      }
    });
    document.addEventListener('visibilitychange', schedule);

    slider.addEventListener('keydown', (event) => {
      if (event.key === 'ArrowLeft') {
        event.preventDefault();
        goTo(current - 1);
        schedule();
      }
      if (event.key === 'ArrowRight') {
        event.preventDefault();
        goTo(current + 1);
        schedule();
      }
    });

    goTo(0);
    reflectState();
    schedule();
  }

  initReviewSlider();
})();
