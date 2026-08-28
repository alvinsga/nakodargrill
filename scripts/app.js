/**
 * Nakodar Grill — Minimal Nordic-Editorial Controller
 * Interactive Menu Accordion & Modal Logic
 */

document.addEventListener('DOMContentLoaded', () => {
  // 1. Dynamic Year
  const yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = new Date().getFullYear();

  // 2. Mobile Dropdown Toggle
  const mobileMenuBtn = document.getElementById('mobileMenuBtn');
  const mobileDropdown = document.getElementById('mobileDropdown');
  const mNavItems = document.querySelectorAll('.m-nav-item');

  if (mobileMenuBtn && mobileDropdown) {
    mobileMenuBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      const isOpen = mobileDropdown.classList.toggle('open');
      mobileMenuBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });

    mNavItems.forEach(item => {
      item.addEventListener('click', () => {
        mobileDropdown.classList.remove('open');
        mobileMenuBtn.setAttribute('aria-expanded', 'false');
      });
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', (e) => {
      if (!mobileMenuBtn.contains(e.target) && !mobileDropdown.contains(e.target)) {
        mobileDropdown.classList.remove('open');
        mobileMenuBtn.setAttribute('aria-expanded', 'false');
      }
    });
  }

  // 3. Interactive Menu Accordion Rows (All Collapsed by Default)
  const menuRows = document.querySelectorAll('.menu-row');

  const toggleRow = (row) => {
    const isCurrentlyActive = row.classList.contains('active');

    // Close all other rows
    menuRows.forEach(r => {
      r.classList.remove('active');
      const arrow = r.querySelector('.row-arrow');
      if (arrow) arrow.textContent = '↗';
    });

    // Toggle clicked row
    if (!isCurrentlyActive) {
      row.classList.add('active');
      const arrow = row.querySelector('.row-arrow');
      if (arrow) arrow.textContent = '→';
      // Smooth scroll to make expanded content visible on mobile
      if (window.innerWidth <= 768) {
        setTimeout(() => {
          row.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        }, 100);
      }
    }
  };

  menuRows.forEach(row => {
    const header = row.querySelector('.menu-row-header');

    // Handle both click (desktop) and touchend (mobile)
    let touchHandled = false;
    let touchMoved = false;

    header.addEventListener('touchstart', () => {
      touchMoved = false;
      touchHandled = false;
    }, { passive: true });

    header.addEventListener('touchmove', () => {
      touchMoved = true;
    }, { passive: true });

    header.addEventListener('touchend', (e) => {
      if (!touchMoved) {
        e.preventDefault(); // Prevent subsequent ghost click
        touchHandled = true;
        toggleRow(row);
      }
    });

    header.addEventListener('click', () => {
      // Skip if already handled by touchend (prevents double-toggle)
      if (touchHandled) {
        touchHandled = false;
        return;
      }
      toggleRow(row);
    });
  });

  // 4. Reservation Modal Controller
  const modal = document.getElementById('reserveModal');
  const openModalBtns = document.querySelectorAll('.open-modal-btn');
  const closeModalBtn = document.getElementById('closeModal');
  const resForm = document.getElementById('resForm');
  const resSuccess = document.getElementById('resSuccess');
  const sClose = document.getElementById('sClose');
  const fDate = document.getElementById('fDate');
  const fTime = document.getElementById('fTime');

  if (fDate) {
    const today = new Date().toISOString().split('T')[0];
    fDate.min = today;
    fDate.value = today;
  }

  const openModal = () => {
    if (resForm) resForm.classList.remove('hidden');
    if (resSuccess) resSuccess.classList.add('hidden');
    if (modal) {
      modal.classList.add('open');
      modal.setAttribute('aria-hidden', 'false');
    }
    document.body.style.overflow = 'hidden';
    if (mobileDropdown) mobileDropdown.classList.remove('open');
  };

  const closeModal = () => {
    if (modal) {
      modal.classList.remove('open');
      modal.setAttribute('aria-hidden', 'true');
    }
    document.body.style.overflow = '';
  };

  openModalBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      openModal();
    });
  });

  if (closeModalBtn) closeModalBtn.addEventListener('click', closeModal);
  if (sClose) sClose.addEventListener('click', closeModal);

  if (modal) {
    modal.addEventListener('click', (e) => {
      if (e.target === modal || e.target.classList.contains('modal-overlay')) {
        closeModal();
      }
    });
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal?.classList.contains('open')) {
      closeModal();
    }
  });

  if (resForm) {
    resForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const name = document.getElementById('fName')?.value || 'Guest';
      const guests = document.getElementById('fGuests')?.value || '2 Guests';
      const time = document.getElementById('fTime')?.value || '5:00 PM';
      const date = document.getElementById('fDate')?.value;

      document.getElementById('sName').textContent = name;
      document.getElementById('sDetails').textContent = `${guests} on ${date} (${time})`;

      resForm.classList.add('hidden');
      resSuccess.classList.remove('hidden');
      resForm.reset();
      if (fDate) fDate.value = new Date().toISOString().split('T')[0];
    });
  }
});
