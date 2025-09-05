document.addEventListener('DOMContentLoaded', () => {
  console.log('employee_settings.js: DOMContentLoaded fired.');
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const mainContent = document.getElementById('mainContent');
  const sidebarCollapsedKey = 'employeeSidebarCollapsed';

  // New elements for settings page sidebar toggle
  const settingsSidebar = document.getElementById('settingsSidebar');
  const offcanvasSidebar = document.getElementById('offcanvasSidebar');

  // Function to initialize tooltips
  function initializeTooltips() {
    // Destroy existing tooltips before re-initializing
    const existingTooltips = document.querySelectorAll('.tooltip');
    existingTooltips.forEach(tooltip => tooltip.remove());

    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
      return new bootstrap.Tooltip(tooltipTriggerEl);
    });
  }

  // Load sidebar state from localStorage
  if (sidebar && mainContent) {
    const isCollapsed = localStorage.getItem(sidebarCollapsedKey) === 'true';
    if (isCollapsed) {
      sidebar.classList.add('collapsed');
      mainContent.classList.add('collapsed');
    }
    // Initialize tooltips on page load, but only once
    initializeTooltips();
  }

  if (sidebarToggle && sidebar && mainContent) {
    const sidebarToggleIcon = sidebarToggle.querySelector('i');
    const ticketsNavLink = document.querySelector('a[data-bs-toggle="collapse"][href="#tickets-collapse"]');
    const ticketsCollapseDiv = document.getElementById('tickets-collapse');

    function updateToggleButtonIcon() {
      if (sidebar.classList.contains('collapsed')) {
        sidebarToggleIcon.classList.remove('bi-x');
        sidebarToggleIcon.classList.add('bi-list');
        if (ticketsCollapseDiv) {
          ticketsCollapseDiv.classList.remove('show');
          ticketsCollapseDiv.style.display = 'none';
        }
        // When sidebar is collapsed, disable collapse for Tickets and make it a direct link
        if (ticketsNavLink) {
          ticketsNavLink.removeAttribute('data-bs-toggle');
          ticketsNavLink.href = '/employee/tickets/';
          ticketsNavLink.setAttribute('aria-expanded', 'false');
        }
      } else {
        sidebarToggleIcon.classList.remove('bi-list');
        sidebarToggleIcon.classList.add('bi-x');
        // When sidebar is expanded, enable collapse for Tickets
        if (ticketsNavLink) {
          ticketsNavLink.setAttribute('data-bs-toggle', 'collapse');
          ticketsNavLink.href = '#tickets-collapse';
          // The 'show' class will be handled by Django template based on request.path,
          // but we can set aria-expanded to true if it's currently showing
          if (ticketsCollapseDiv && ticketsCollapseDiv.classList.contains('show')) {
            ticketsNavLink.setAttribute('aria-expanded', 'true');
          } else {
            ticketsNavLink.setAttribute('aria-expanded', 'false');
          }
        }
        if (ticketsCollapseDiv) {
          ticketsCollapseDiv.style.display = '';
        }
      }
    }

    // Initial update on page load
    // Only attach event listener if sidebarToggle exists 
    if (sidebarToggle) {
      updateToggleButtonIcon();

      sidebarToggle.addEventListener('click', () => {
        console.log('Sidebar toggle clicked!');
        sidebar.classList.toggle('collapsed');
        mainContent.classList.toggle('collapsed');

        // Save sidebar state to localStorage
        const isCollapsed = sidebar.classList.contains('collapsed');
        localStorage.setItem(sidebarCollapsedKey, isCollapsed);

        // Update icon after toggle
        updateToggleButtonIcon();
      });
    }

    // Handle click on Tickets nav link to prevent sidebar expansion when collapsed
    if (ticketsNavLink) {
      ticketsNavLink.addEventListener('click', (e) => {
        if (sidebar.classList.contains('collapsed')) {
          e.preventDefault();
          window.location.href = '/employee/tickets/';
        }
      });
    }

    // Handle clicks on sub-links within the tickets-collapse dropdown
    const ticketsCollapseSubLinks = document.querySelectorAll('#tickets-collapse .nav-link');
    ticketsCollapseSubLinks.forEach(link => {
      link.addEventListener('click', (e) => {
        if (sidebar.classList.contains('collapsed')) {
          e.preventDefault();
          e.stopPropagation();
          window.location.href = e.currentTarget.href;
        }
      });
    });

    // Prevent tickets-collapse from showing when sidebar is collapsed
    if (ticketsCollapseDiv) {
      ticketsCollapseDiv.addEventListener('show.bs.collapse', (e) => {
        if (sidebar.classList.contains('collapsed')) {
          e.preventDefault();
        }
      });
    }
  }

  // Custom tab activation logic for settings page
  const settingsNavLinks = document.querySelectorAll('#settingsList .nav-link[data-section]');
  const settingsSections = document.querySelectorAll('.settings-section');

  function activateSettingsSection(sectionId) {
    // Hide all sections
    settingsSections.forEach(section => {
      section.style.display = 'none';
      section.classList.remove('show', 'active');
    });

    // Remove active class from all nav links
    settingsNavLinks.forEach(link => link.classList.remove('active'));

    // Show the target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
      targetSection.style.display = 'block';
      targetSection.classList.add('show', 'active');
    }

    // Add active class to the clicked nav link
    const targetNavLink = document.querySelector(`#settingsList a[data-section="${sectionId}"]`);
    if (targetNavLink) {
      targetNavLink.classList.add('active');
    }

    // Update URL hash without reloading
    history.pushState(null, '', `#${sectionId}`);
  }

  // Ensure the settingsList is visible on the settings page
  const settingsPageBody = document.querySelector('body.settings-page-body');
  if (settingsPageBody) {
    const settingsList = document.getElementById('settingsList');
    if (settingsList) {
      settingsList.style.display = 'flex';
    }
  }

  settingsNavLinks.forEach(link => {
    link.addEventListener('click', function(event) {
      event.preventDefault();
      const sectionId = this.getAttribute('data-section');
      activateSettingsSection(sectionId);
    });
  });

  // Initial tab activation based on URL hash or default to first tab
  const initialHash = window.location.hash.substring(1);
  if (initialHash) {
    const targetTabLink = document.querySelector(`#settingsList a[data-section="${initialHash}"]`);
    if (targetTabLink) {
      activateSettingsSection(initialHash);
    } else {
      // If hash doesn't match any tab, default to account-security
      activateSettingsSection('account-security');
    }
  } else {
    // Default to account-security if no hash
    activateSettingsSection('account-security');
  }

  // Generic Save button functionality for all settings forms
  document.querySelectorAll('.btn-save').forEach(saveBtn => {
    saveBtn.addEventListener('click', function(event) {
      event.preventDefault();
      const form = this.closest('form');
      const originalText = this.innerHTML;
      this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving...';
      this.disabled = true;

      // Submit the form after a short delay to show animation
      setTimeout(() => {
        form.submit();
      }, 500);
    });
  });

  // Generic Cancel button functionality for all settings forms
  document.querySelectorAll('.cancel-button').forEach(cancelBtn => {
    cancelBtn.addEventListener('click', function() {
      const form = this.closest('form');
      if (form) {
        form.reset();
        // For file inputs, clear the value if needed (as reset() might not clear file input)
        form.querySelectorAll('input[type="file"]').forEach(fileInput => {
          fileInput.value = '';
        });
      }
    });
  });

  // Sidebar behavior for settings page
  if (offcanvasSidebar && settingsSidebar && body.classList.contains('settings-page-active')) {
    const offcanvas = new bootstrap.Offcanvas(offcanvasSidebar);

    // When the offcanvas sidebar is shown
    offcanvasSidebar.addEventListener('show.bs.offcanvas', function () {
      if (body.classList.contains('settings-page-active')) {
        settingsSidebar.style.display = 'none';
      }
    });

    // When the offcanvas sidebar is hidden
    offcanvasSidebar.addEventListener('hidden.bs.offcanvas', function () {
      if (body.classList.contains('settings-page-active')) {
        settingsSidebar.style.display = 'flex';
        // Let Bootstrap handle the complete removal/reset of the offcanvas state
      }
    });

    // Override the default close button behavior for the offcanvas on settings page
    const offcanvasCloseButton = offcanvasSidebar.querySelector('.btn-close');
    if (offcanvasCloseButton) {
      offcanvasCloseButton.addEventListener('click', function(event) {
        if (body.classList.contains('settings-page-active')) {
          event.preventDefault();
          offcanvas.hide();
        }
        // If not on settings page, default Bootstrap behavior applies (collapse)
      });
    }
  }
});
