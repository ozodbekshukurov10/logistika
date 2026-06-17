/* ============================================================
   LOGIX MAIN INTERACTIVE SYSTEM & ANIMATION CONTROLLER
   Smooth Scrolling, Page Loader, Navigation, Dropdowns, Counter Stats
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  const fallbackImage = '/static/images/logistics-hero.svg';

  document.querySelectorAll('img').forEach((img) => {
    img.addEventListener('error', () => {
      if (img.dataset.fallbackApplied === 'true') return;
      img.dataset.fallbackApplied = 'true';
      img.src = fallbackImage;
      img.classList.add('image-fallback-applied');
    });
  });

  document.querySelectorAll('video.hero-video').forEach((video) => {
    video.addEventListener('error', () => {
      video.classList.add('hero-video--failed');
    });
  });

  
  // ============================================================
  // PAGE LOADER FADE OUT
  // ============================================================
  const loader = document.getElementById('page-loader');
  if (loader) {
    setTimeout(() => {
      loader.classList.add('loaded');
      setTimeout(() => loader.remove(), 600);
    }, 400);
  }

  // ============================================================
  // SCROLLED NAVIGATION STYLING
  // ============================================================
  const nav = document.getElementById('logix-nav');
  const checkNavScroll = () => {
    if (window.scrollY > 40) {
      nav.classList.add('scrolled');
    } else {
      nav.classList.remove('scrolled');
    }
  };
  
  if (nav) {
    window.addEventListener('scroll', checkNavScroll);
    checkNavScroll();
  }

  // ============================================================
  // MOBILE MENU OVERLAY
  // ============================================================
  const hamburger = document.getElementById('nav-hamburger');
  const closeBtn = document.getElementById('mobile-nav-close');
  const overlay = document.getElementById('mobile-overlay');

  if (hamburger && overlay) {
    hamburger.addEventListener('click', () => overlay.classList.add('open'));
  }
  if (closeBtn && overlay) {
    closeBtn.addEventListener('click', () => overlay.classList.remove('open'));
  }

  // ============================================================
  // NOTIFICATIONS & USER DROPDOWNS
  // ============================================================
  const toggleDropdown = (btnId, dropdownId) => {
    const btn = document.getElementById(btnId);
    const dropdown = document.getElementById(dropdownId);
    
    if (btn && dropdown) {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        dropdown.classList.toggle('open');
        
        // Close other dropdowns
        const others = ['notif-dropdown', 'user-dropdown'].filter(id => id !== dropdownId);
        others.forEach(id => document.getElementById(id)?.classList.remove('open'));
      });
    }
  };

  toggleDropdown('notif-toggle', 'notif-dropdown');
  toggleDropdown('user-menu-toggle', 'user-dropdown');

  // Close dropdowns on clicking outside
  document.addEventListener('click', () => {
    document.getElementById('notif-dropdown')?.classList.remove('open');
    document.getElementById('user-dropdown')?.classList.remove('open');
  });

  // ============================================================
  // GSAP SCROLL TRIGGERS & HERO SPEEDS
  // ============================================================
  if (typeof gsap !== 'undefined') {
    gsap.registerPlugin(ScrollTrigger);

    // Hero Animations
    const tl = gsap.timeline();
    tl.from('[data-gsap="fade-up"]', {
      y: 30,
      opacity: 0,
      duration: 1,
      stagger: 0.2,
      ease: 'power4.out',
      delay: 0.3
    });

    // Parallax background scroll
    const parallaxBg = document.querySelector('[data-gsap="parallax"]');
    if (parallaxBg) {
      gsap.to(parallaxBg, {
        backgroundPositionY: '30%',
        ease: 'none',
        scrollTrigger: {
          trigger: '#parallax-section',
          start: 'top bottom',
          end: 'bottom top',
          scrub: true
        }
      });
    }

    // Scroll reveal cards
    gsap.utils.toArray('[data-gsap="card"]').forEach(card => {
      gsap.from(card, {
        y: 40,
        opacity: 0,
        duration: 0.8,
        ease: 'power3.out',
        scrollTrigger: {
          trigger: card,
          start: 'top 85%'
        }
      });
    });

    // Statistic counters increment triggers
    const statsTriggered = new Set();
    gsap.utils.toArray('.counter-animate, .stat-number').forEach(stat => {
      const targetVal = parseInt(stat.getAttribute('data-target') || '0', 10);
      if (isNaN(targetVal)) return;

      ScrollTrigger.create({
        trigger: stat,
        start: 'top 90%',
        onEnter: () => {
          if (statsTriggered.has(stat)) return;
          statsTriggered.add(stat);
          let current = 0;
          const step = Math.ceil(targetVal / 50);
          const interval = setInterval(() => {
            current += step;
            if (current >= targetVal) {
              stat.textContent = targetVal.toLocaleString();
              clearInterval(interval);
            } else {
              stat.textContent = current.toLocaleString();
            }
          }, 20);
        }
      });
    });
  } else {
    // Pure JS fallback counter when GSAP is not loaded
    const counters = document.querySelectorAll('.counter-animate, .stat-number');
    counters.forEach(counter => {
      const targetVal = parseInt(counter.getAttribute('data-target') || '0', 10);
      if (targetVal > 0) counter.textContent = targetVal.toLocaleString();
    });
  }

});
