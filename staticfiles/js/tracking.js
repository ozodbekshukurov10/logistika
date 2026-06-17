/* ============================================================
   LOGIX TRACKING UX HELPERS
   Advanced maps interactions, pulse animations
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  const trackForm = document.querySelector('.tracking-search-form');
  if (trackForm) {
    trackForm.addEventListener('submit', (e) => {
      const input = document.querySelector('.tracking-search-input');
      if (input && !input.value.trim()) {
        e.preventDefault();
        input.style.borderColor = '#dc3545';
        setTimeout(() => {
          input.style.borderColor = 'var(--gray-800)';
        }, 2000);
      }
    });
  }

});
