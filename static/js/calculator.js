/* ============================================================
   LOGIX CALCULATOR & SHIPPING BOOKING UTILITIES
   Real-time dimensions calculation, step indicators, form validation
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  const calcForm = document.getElementById('calc-form');
  if (calcForm) {
    const weightInput = document.getElementById('id_weight_kg');
    const lengthInput = document.getElementById('id_length_cm');
    const widthInput = document.getElementById('id_width_cm');
    const heightInput = document.getElementById('id_height_cm');

    const updateVolumetricWeight = () => {
      const length = parseFloat(lengthInput?.value || '0');
      const width = parseFloat(widthInput?.value || '0');
      const height = parseFloat(heightInput?.value || '0');
      
      if (length > 0 && width > 0 && height > 0) {
        // Volumetric ratio standard: (L * W * H) / 5000
        const volWeight = (length * width * height) / 5000;
        const infoEl = document.getElementById('volumetric-info') || document.createElement('div');
        infoEl.id = 'volumetric-info';
        infoEl.style.fontSize = '0.8rem';
        infoEl.style.color = 'var(--silver)';
        infoEl.style.marginTop = '0.5rem';
        infoEl.innerHTML = `<i class="bi bi-info-circle"></i> Volumetric Weight: <strong>${volWeight.toFixed(2)} kg</strong>`;
        
        weightInput?.parentNode?.appendChild(infoEl);
      }
    };

    [lengthInput, widthInput, heightInput].forEach(input => {
      input?.addEventListener('input', updateVolumetricWeight);
    });
  }

});
