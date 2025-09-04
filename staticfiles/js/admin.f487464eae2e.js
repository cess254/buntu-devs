document.addEventListener('DOMContentLoaded', () => {
  console.log('admin.js: DOMContentLoaded fired.');
  const sidebarToggle = document.getElementById('sidebarToggle'); // For the main sidebar toggle on desktop
  const sidebar = document.getElementById('sidebar'); // The main sidebar
  const mainContent = document.getElementById('mainContent'); // The main content area
  const sidebarCollapsedKey = 'sidebarCollapsed'; // Key for localStorage

  // New elements for settings page sidebar toggle
  const toggleMainSidebarBtn = document.getElementById('toggleMainSidebarBtn'); // Button in settings.html
  const settingsSidebar = document.getElementById('settingsSidebar'); // The settings sidebar
  const offcanvasSidebar = document.getElementById('offcanvasSidebar'); // The offcanvas sidebar for mobile

  // Function to toggle the main sidebar visibility and manage its state
  function toggleMainSidebar() {
    if (sidebar) {
      sidebar.classList.toggle('d-none'); // Toggle d-none class for main sidebar
      sidebar.classList.toggle('d-lg-flex'); // Ensure it's flex on large screens when open
      sidebar.classList.toggle('main-sidebar-overlay'); // Add overlay class for positioning
      
      // Adjust main content margin if needed, though overlay might not require it
      if (mainContent) {
        if (sidebar.classList.contains('d-none')) {
          mainContent.style.marginLeft = '0';
        } else {
          // This might need to be dynamic based on sidebar width
          mainContent.style.marginLeft = '240px'; // Assuming sidebar width is 240px
        }
      }
    }
  }

  // Event listener for the toggleMainSidebarBtn on the settings page
  if (toggleMainSidebarBtn) {
    toggleMainSidebarBtn.addEventListener('click', () => {
      console.log('toggleMainSidebarBtn clicked!');
      toggleMainSidebar();
      // If the main sidebar is opened, ensure the settings sidebar is hidden on small screens
      if (!sidebar.classList.contains('d-none') && settingsSidebar) {
        settingsSidebar.classList.add('d-none');
      }
    });
  }

  // Close main sidebar when offcanvas is shown (for mobile responsiveness)
  if (offcanvasSidebar) {
    offcanvasSidebar.addEventListener('show.bs.offcanvas', () => {
      if (sidebar && !sidebar.classList.contains('d-none')) {
        toggleMainSidebar();
      }
    });
  }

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

  // Notification marking logic
  const notificationLinks = document.querySelectorAll('.list-group-item a[data-notification-id]');
  notificationLinks.forEach(link => {
    link.addEventListener('click', function(event) {
      const notificationId = this.dataset.notificationId;
      const listItem = this.closest('.list-group-item');

      if (listItem && listItem.classList.contains('notification-unread')) {
        event.preventDefault(); 
        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

        fetch(`/admin/mark_notification_read_ajax/${notificationId}/`, {
          method: 'POST',
          headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
          },
          body: JSON.stringify({ notification_id: notificationId })
        })
        .then(response => response.json())
        .then(data => {
          if (data.success) {
            listItem.classList.remove('notification-unread');
            listItem.classList.add('notification-read');
            link.classList.remove('fw-bold');
            window.location.href = link.href;
          } else {
            console.error('Failed to mark notification as read:', data.message);
            window.location.href = link.href;
          }
        })
        .catch(error => {
          console.error('Error marking notification as read:', error);
          window.location.href = link.href;
        });
      }
    });
  });

  if (sidebarToggle && sidebar && mainContent) {
    const sidebarToggleIcon = sidebarToggle.querySelector('i');
    const ticketsNavLink = document.querySelector('a[data-bs-toggle="collapse"][href="#tickets-collapse"]');
    const ticketsCollapseDiv = document.getElementById('tickets-collapse');

    function updateToggleButtonIcon() {
      if (sidebar.classList.contains('collapsed')) {
        sidebarToggleIcon.classList.remove('bi-x');
        sidebarToggleIcon.classList.add('bi-list');
        if (ticketsCollapseDiv) {
          ticketsCollapseDiv.classList.remove('show'); // Ensure sub-menu is hidden when sidebar is collapsed
          ticketsCollapseDiv.style.display = 'none'; // Explicitly hide the collapse div
        }
        // When sidebar is collapsed, disable collapse for Tickets and make it a direct link
        if (ticketsNavLink) {
          ticketsNavLink.removeAttribute('data-bs-toggle');
          ticketsNavLink.href = '/admin/tickets/'; // Direct link to main tickets page
          ticketsNavLink.setAttribute('aria-expanded', 'false'); // Explicitly set aria-expanded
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
          ticketsCollapseDiv.style.display = ''; // Revert to default display
        }
      }
    }

    // Initial update on page load
    // Only attach event listener if sidebarToggle exists (i.e., on desktop)
    if (sidebarToggle) {
      updateToggleButtonIcon();

      sidebarToggle.addEventListener('click', () => {
        console.log('Sidebar toggle clicked!'); // Debugging line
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
          e.preventDefault(); // Prevent Bootstrap collapse from triggering
          window.location.href = '/admin/tickets/'; // Manually navigate
        }
      });
    }

    // Handle clicks on sub-links within the tickets-collapse dropdown
    const ticketsCollapseSubLinks = document.querySelectorAll('#tickets-collapse .nav-link');
    ticketsCollapseSubLinks.forEach(link => {
      link.addEventListener('click', (e) => {
        if (sidebar.classList.contains('collapsed')) {
          e.preventDefault(); // Prevent default navigation
          e.stopPropagation(); // Stop event from bubbling up to parent collapse
          window.location.href = e.currentTarget.href; // Manually navigate
        }
      });
    });

    // Prevent tickets-collapse from showing when sidebar is collapsed
    if (ticketsCollapseDiv) {
      ticketsCollapseDiv.addEventListener('show.bs.collapse', (e) => {
        if (sidebar.classList.contains('collapsed')) {
          e.preventDefault(); // Prevent the collapse from showing
        }
      });
    }
  }

  // Handle entries-per-page dropdown for clients page
  const clientsEntriesPerPageSelect = document.getElementById('entries-per-page');
  if (clientsEntriesPerPageSelect) {
    clientsEntriesPerPageSelect.addEventListener('change', function() {
      const selectedValue = this.value;
      const currentUrl = new URL(window.location.href);
      currentUrl.searchParams.set('per_page', selectedValue);
      currentUrl.searchParams.set('page', 1); // Reset to first page when changing entries per page
      window.location.href = currentUrl.toString();
    });
  }

  // Handle entries-per-page dropdown for employees page
  const employeesEntriesPerPageSelect = document.getElementById('employees-entries-per-page');
  if (employeesEntriesPerPageSelect) {
    employeesEntriesPerPageSelect.addEventListener('change', function() {
      const selectedValue = this.value;
      const currentUrl = new URL(window.location.href);
      currentUrl.searchParams.set('per_page', selectedValue);
      currentUrl.searchParams.set('page', 1); // Reset to first page when changing entries per page
      window.location.href = currentUrl.toString();
    });
  }

  // Handle entries-per-page dropdown for comments page
  const commentsPerPageSelect = document.getElementById('comments-per-page-select');
  if (commentsPerPageSelect) {
    commentsPerPageSelect.addEventListener('change', function() {
      const selectedValue = this.value;
      const currentUrl = new URL(window.location.href);
      currentUrl.searchParams.set('per_page', selectedValue);
      currentUrl.searchParams.set('page', 1); // Reset to first page when changing entries per page
      window.location.href = currentUrl.toString();
    });
  }

  // Handle tab switching for comments page
  const commentsTabButtons = document.querySelectorAll('#commentsTab button[data-bs-toggle="tab"]');
  commentsTabButtons.forEach(button => {
    button.addEventListener('shown.bs.tab', function (event) {
      const newTabId = event.target.id.replace('-tab', ''); // e.g., 'all-comments'
      const currentUrl = new URL(window.location.href);
      currentUrl.searchParams.set('tab', newTabId);
      currentUrl.searchParams.set('page', 1); // Reset to first page when changing tabs
      window.location.href = currentUrl.toString();
    });
  });


  // Helper function to display Bootstrap Toasts
  function showToast(message, type = 'success') { // type can be 'success', 'danger', 'info', 'warning'
    const toastContainer = document.body;
    const bgColorClass = type === 'success' ? 'bg-success' : (type === 'danger' ? 'bg-danger' : 'bg-info'); // Add more types if needed
    const toastHtml = `
      <div class="toast align-items-center text-white ${bgColorClass} border-0" role="alert" aria-live="assertive" aria-atomic="true">
        <div class="d-flex">
          <div class="toast-body">
            ${message}
          </div>
          <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
        </div>
      </div>
    `;
    const toastElement = document.createElement('div');
    toastElement.innerHTML = toastHtml;
    toastContainer.appendChild(toastElement.firstElementChild);
    const toast = new bootstrap.Toast(toastElement.firstElementChild, { autohide: true, delay: 5000 });
    toast.show();
  }

  // Initialize Bootstrap Toasts (for static toasts, if any)
  var toastElList = [].slice.call(document.querySelectorAll('.toast'));
  var toastList = toastElList.map(function (toastEl) {
    return new bootstrap.Toast(toastEl, { autohide: true, delay: 5000 });
  });
  toastList.forEach(toast => toast.show());

  // Initialize Bootstrap Alerts for dismissal
  var alertList = document.querySelectorAll('.alert-dismissible');
  alertList.forEach(function (alert) {
    new bootstrap.Alert(alert);
  });

  const searchInput = document.getElementById('globalSearchInput');
  const dropdown = document.getElementById('searchDropdown');
  const searchForm = searchInput ? searchInput.closest('form') : null; // Get the parent form

  let debounceTimeout;

  // Ensure searchInput and dropdown exist before adding event listeners
  if (searchInput && dropdown && searchForm) {
    searchInput.addEventListener('input', function () {
      clearTimeout(debounceTimeout);

      const query = this.value.trim();
      if (query.length < 2) {
        dropdown.style.display = 'none';
        return;
      }

      debounceTimeout = setTimeout(() => {
        fetch(`/admin/search/?q=${encodeURIComponent(query)}`)
          .then(res => res.json())
          .then(data => {
            renderDropdown(data);
          });
      }, 300);
    });

    // Add submit event listener to the form
    searchForm.addEventListener('submit', function(event) {
      const query = searchInput.value.trim();
      if (query.length === 0) {
        event.preventDefault(); // Prevent default form submission
        if (window.location.search.includes('q=')) {
          const currentUrl = new URL(window.location.href);
          currentUrl.searchParams.delete('q');
          window.location.href = currentUrl.toString(); // Navigate to the current page without the search query
        } else {
          // If no 'q' parameter and input is empty, just hide dropdown
          dropdown.style.display = 'none';
        }
      }
    });
  }

  function renderDropdown(data) {
    if (!data) return;

    let html = '';

    if (data.tickets.length > 0) {
      html += `<h6 class="dropdown-header">🎫 Tickets</h6>`;
      data.tickets.forEach(ticket => {
        html += `<a class="dropdown-item" href="/admin/tickets/#ticket-${ticket.id}">${ticket.title}</a>`;
      });
    }

    if (data.clients.length > 0) {
      html += `<h6 class="dropdown-header">👤 Clients</h6>`;
      data.clients.forEach(client => {
        html += `<a class="dropdown-item" href="/admin/clients/#client-${client.id}">${client.name}</a>`;
      });
    }

    if (data.employees.length > 0) {
      html += `<h6 class="dropdown-header">🛠 Employees</h6>`;
      data.employees.forEach(emp => {
        html += `<a class="dropdown-item" href="/admin/employees/#employee-${emp.id}">${emp.name}</a>`;
      });
    }

    if (!html) html = `<span class="dropdown-item text-muted">No results found</span>`;

    dropdown.innerHTML = html;
    dropdown.style.display = 'block';
  }
  document.addEventListener('click', function (e) {
    if (!searchInput.contains(e.target) && !dropdown.contains(e.target)) {
      dropdown.style.display = 'none';
    }
  });

  // Prevent sidebar tickets dropdown from closing on item click
  const ticketsDropdownMenu = document.querySelector('#ticketsDropdown + .dropdown-menu');
  if (ticketsDropdownMenu) {
    ticketsDropdownMenu.addEventListener('click', function (e) {
      e.stopPropagation();
    });
  }

  //messages
  // Edit modal
  const editClientModal = document.getElementById('editClientModal');
  if (editClientModal) {
    editClientModal.addEventListener('show.bs.modal', function (event) {
      const btn = event.relatedTarget;
      document.getElementById('edit-client-id').value = btn.getAttribute('data-id');
      document.getElementById('edit-name').value = btn.getAttribute('data-name');
      document.getElementById('edit-email').value = btn.getAttribute('data-email');
      document.getElementById('edit-phone').value = btn.getAttribute('data-phone');

      // Set the status dropdown value
      const editStatusSelect = document.getElementById('edit-status');
      if (editStatusSelect) {
        editStatusSelect.value = btn.getAttribute('data-status');
      }
    });
  }
  // Delete modal
  const deleteModal = document.getElementById('confirmDeleteModal');
  if (deleteModal) {
    deleteModal.addEventListener('show.bs.modal', function (event) {
      const btn = event.relatedTarget;
      const clientId = btn.getAttribute('data-id');
      const clientName = btn.getAttribute('data-name');

      document.getElementById('deleteClientName').textContent = clientName;
      document.getElementById('deleteClientForm').action = `/admin/clients/delete/${clientId}/`;
    });
  }

  // Auto-close flash messages
  setTimeout(() => {
    document.querySelectorAll('.alert').forEach(alert => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) {
        bsAlert.close();
      }
    });
  }, 3000);

  // Handle client status toggle confirmation
  const toggleClientStatusForms = document.querySelectorAll('.toggle-client-status-form');
  let currentClientStatusForm = null; // To store the form that triggered the modal

  toggleClientStatusForms.forEach(form => {
    form.addEventListener('submit', function(event) {
      const statusInput = this.querySelector('input[name="status"]');
      const currentStatusButton = this.querySelector('button[type="submit"]');
      // Ensure clientName is correctly extracted from the row
      const clientRow = currentStatusButton.closest('tr');
      const clientName = clientRow ? clientRow.querySelector('td:first-child').textContent.trim() : 'this client';

      if (statusInput && statusInput.value === 'inactive') {
        event.preventDefault(); // Prevent immediate form submission
        currentClientStatusForm = this; // Store reference to the form

        // Populate modal with client name
        const inactivateClientNameElement = document.getElementById('inactivateClientName');
        if (inactivateClientNameElement) {
          inactivateClientNameElement.textContent = clientName;
        }

        // Show the confirmation modal
        const confirmInactivateModal = new bootstrap.Modal(document.getElementById('confirmInactivateModal'));
        confirmInactivateModal.show();
      }
      // If status is 'active' (changing from inactive to active), allow normal submission
    });
  });

  // Handle confirmation button click in the inactivate modal
  const confirmInactivateBtn = document.getElementById('confirmInactivateBtn');
  if (confirmInactivateBtn) {
    confirmInactivateBtn.addEventListener('click', function() {
      if (currentClientStatusForm) {
        // Submit the stored form
        currentClientStatusForm.submit();
        // Hide the modal
        const confirmInactivateModal = bootstrap.Modal.getInstance(document.getElementById('confirmInactivateModal'));
        if (confirmInactivateModal) {
          confirmInactivateModal.hide();
        }
      }
    });
  }

  // Handle employee status toggle confirmation
  const toggleEmployeeStatusForms = document.querySelectorAll('form[action*="toggle-employee-status"]');
  let currentEmployeeStatusForm = null;

  toggleEmployeeStatusForms.forEach(form => {
    form.addEventListener('submit', function(event) {
      const statusInput = this.querySelector('input[name="status"]');
      const currentStatusButton = this.querySelector('button[type="button"]'); // It's a button for active status
      const employeeRow = currentStatusButton.closest('tr');
      const employeeName = employeeRow ? employeeRow.querySelector('td:nth-child(2)').textContent.trim() : 'this employee'; // Assuming name is in the second td

      if (statusInput && statusInput.value === 'inactive') {
        event.preventDefault();
        currentEmployeeStatusForm = this;

        const deactivateEmployeeNameElement = document.getElementById('deactivate-employee-name');
        if (deactivateEmployeeNameElement) {
          deactivateEmployeeNameElement.textContent = employeeName;
        }

        const confirmDeactivateEmployeeModal = new bootstrap.Modal(document.getElementById('confirmDeactivateEmployeeModal'));
        confirmDeactivateEmployeeModal.show();
      }
    });
  });

  // The confirm button for employee deactivation is already handled in employees.html's inline script
  // No need to duplicate here, just ensure the form action is correctly set by the modal's show.bs.modal listener.

  // Global variables to track original values for priority changes
  let originalPriority = '';
  let currentTicketData = {}; // Used for priority change modal

  // Function to populate and show the edit modal (if still used for other edits)
  function populateAndShowEditModal(button) {
    originalPriority = button.getAttribute('data-priority');

    currentTicketData = {
      id: button.getAttribute('data-id'),
      title: button.getAttribute('data-title'),
      description: button.getAttribute('data-description'),
      priority: button.getAttribute('data-priority'),
      status: button.getAttribute('data-status'),
      deadline: button.getAttribute('data-deadline'),
      technician: button.getAttribute('data-technician'),
      technicianName: button.getAttribute('data-technician-name'),
      clientId: button.getAttribute('data-client-id'),
      clientName: button.getAttribute('data-client-name')
    };

    // Assuming editTicketModal still exists for other purposes, populate its fields
    const editTicketId = document.getElementById('edit-ticket-id');
    if (editTicketId) editTicketId.value = currentTicketData.id;
    const editTitle = document.getElementById('edit-title');
    if (editTitle) editTitle.value = currentTicketData.title;
    const editDescription = document.getElementById('edit-description');
    if (editDescription) editDescription.value = currentTicketData.description;
    const editPriority = document.getElementById('edit-priority');
    if (editPriority) editPriority.value = currentTicketData.priority;
    const editStatus = document.getElementById('edit-status');
    if (editStatus) editStatus.value = currentTicketData.status;
    const editDeadline = document.getElementById('edit-deadline');
    if (editDeadline) editDeadline.value = currentTicketData.deadline;
    const editTechnician = document.getElementById('edit-technician');
    if (editTechnician) editTechnician.value = currentTicketData.technician;
    const editClient = document.getElementById('edit-client');
    if (editClient) editClient.value = currentTicketData.clientId;
    const editClientDisplay = document.getElementById('edit-client-display');
    if (editClientDisplay) editClientDisplay.value = currentTicketData.clientName;

    const editModal = new bootstrap.Modal(document.getElementById('editTicketModal'));
    editModal.show();
  }

  // Handle View and Reassign buttons
  // View Ticket
  document.querySelectorAll('.view-ticket').forEach(link => {
    link.addEventListener('click', function () {
      document.getElementById('view-title').textContent = this.dataset.title;
      document.getElementById('view-status').textContent = this.dataset.status.replace(/_/g, ' ').charAt(0).toUpperCase() +
        this.dataset.status.slice(1).replace(/_/g, ' ');
      document.getElementById('view-description').textContent = this.dataset.description;
      document.getElementById('view-creator').textContent = this.dataset.creator;
      document.getElementById('view-client').textContent = this.dataset.client;
      document.getElementById('view-deadline').textContent = this.dataset.deadline || 'No deadline set';
    });
  });

  // Reassign Ticket
  document.querySelectorAll('.reassign-ticket').forEach(link => {
    link.addEventListener('click', function (event) {
      const button = event.currentTarget;
      document.getElementById('reassign-ticket-id').value = button.getAttribute('data-id');
      document.getElementById('reassign-modal-ticket-title').textContent = `#${button.getAttribute('data-id')} - ${button.getAttribute('data-title')}`;
      document.getElementById('reassign-current-technician-id').value = button.getAttribute('data-technician');
      document.getElementById('reassign-current-technician-name').textContent = button.getAttribute('data-technician-name') || 'Unassigned';

      const newTechnicianSelect = document.getElementById('new-technician-select');
      newTechnicianSelect.value = button.getAttribute('data-technician');

      document.getElementById('reassign-error-message').classList.add('d-none');
      document.getElementById('reassign-error-message').textContent = '';

      const reassignModal = new bootstrap.Modal(document.getElementById('reassignTicketModal'));
      reassignModal.show();
    });
  });

  // Handle Reassign Ticket form submission
  const reassignForm = document.getElementById('reassign-ticket-form');
  if (reassignForm) {
    reassignForm.addEventListener('submit', function(event) {
      event.preventDefault();

      const ticketId = document.getElementById('reassign-ticket-id').value;
      const newTechnicianId = document.getElementById('new-technician-select').value;
      const currentTechnicianId = document.getElementById('reassign-current-technician-id').value;
      const ticketTitle = document.getElementById('reassign-modal-ticket-title').textContent;
      const newTechnicianName = document.getElementById('new-technician-select').selectedOptions[0].text;
      const currentTechnicianName = document.getElementById('reassign-current-technician-name').textContent;
      const errorMessageDiv = document.getElementById('reassign-error-message');

      if (newTechnicianId === currentTechnicianId) {
        errorMessageDiv.textContent = 'Please select a different technician to reassign the ticket.';
        errorMessageDiv.classList.remove('d-none');
        return;
      }

      fetch(reassignForm.action, {
        method: 'POST',
        headers: {
          'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ticket_id: ticketId,
          new_technician_id: newTechnicianId
        })
      })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          bootstrap.Modal.getInstance(document.getElementById('reassignTicketModal')).hide();

          const toastContainer = document.body;
          const toastHtml = `
            <div class="toast align-items-center text-white bg-success border-0" role="alert" aria-live="assertive" aria-atomic="true">
              <div class="d-flex">
                <div class="toast-body">
                  Ticket ${ticketTitle} has been reassigned from ${currentTechnicianName} to ${newTechnicianName}.
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
              </div>
            </div>
          `;
          const toastElement = document.createElement('div');
          toastElement.innerHTML = toastHtml;
          toastContainer.appendChild(toastElement.firstElementChild);
          const toast = new bootstrap.Toast(toastElement.firstElementChild, { autohide: true, delay: 5000 });
          toast.show();

          const ticketRow = document.querySelector(`tr.clickable-row td:first-child:contains("${ticketId.split(' - ')[0].replace('#', '')}")`).closest('tr');
          if (ticketRow) {
            const assigneeCell = ticketRow.querySelector('td:nth-child(5)');
            if (assigneeCell) {
              assigneeCell.textContent = newTechnicianName;
            }
            const reassignButton = ticketRow.nextElementSibling.querySelector('.reassign-ticket');
            if (reassignButton) {
              reassignButton.setAttribute('data-technician', newTechnicianId);
              reassignButton.setAttribute('data-technician-name', newTechnicianName);
            }
          }

        } else {
          errorMessageDiv.textContent = data.message || 'Unable to reassign ticket. Please try again.';
          errorMessageDiv.classList.remove('d-none');
        }
      })
      .catch(error => {
        console.error('Error:', error);
        errorMessageDiv.textContent = 'An unexpected error occurred. Please try again.';
        errorMessageDiv.classList.remove('d-none');
      });
    });
  }

  // Handle Save Changes Button with Validation (for general edit modal, if it still exists)
  const saveChangesBtn = document.getElementById('save-changes-btn');

  if (saveChangesBtn) {
    saveChangesBtn.addEventListener('click', function() {
      const currentPriority = document.getElementById('edit-priority').value;
      const currentTechnician = document.getElementById('edit-technician').value;
      const currentTechnicianText = document.getElementById('edit-technician').selectedOptions[0].text;

      const priorityChanged = currentPriority !== originalPriority;
      const technicianChanged = currentTechnician !== originalTechnician;

      if (priorityChanged && technicianChanged) {
        showPriorityChangeModal(currentPriority, currentTechnician, currentTechnicianText);
      } else if (priorityChanged) {
        showPriorityChangeModal(currentPriority, currentTechnician, currentTechnicianText);
      } else if (technicianChanged) {
        // This path should ideally be handled by the new reassign modal
        // For now, keeping it for compatibility if editTicketModal is still used for technician changes
        showTechnicianChangeModal(currentTechnician, currentTechnicianText, currentPriority);
      } else {
        document.getElementById('edit-ticket-form').submit();
      }
    });
  }

  function showPriorityChangeModal(newPriority, newTechnician, newTechnicianText) {
    document.getElementById('priority-ticket-title').textContent = currentTicketData.title;
    document.getElementById('current-priority').textContent = originalPriority.charAt(0).toUpperCase() + originalPriority.slice(1);
    document.getElementById('new-priority').textContent = newPriority.charAt(0).toUpperCase() + newPriority.slice(1);
    document.getElementById('priority-technician').textContent = newTechnicianText || 'Unassigned';

    const priorityModal = new bootstrap.Modal(document.getElementById('priorityChangeModal'));
    priorityModal.show();
  }

  // This function is now largely redundant if reassignTicketModal is used, but kept for existing priority change flow
  function showTechnicianChangeModal(newTechnician, newTechnicianText, currentPriority) {
    document.getElementById('reassign-ticket-title').textContent = currentTicketData.title;
    document.getElementById('current-technician').textContent = originalTechnicianName || 'Unassigned';
    document.getElementById('new-technician').textContent = newTechnicianText || 'Unassigned';
    document.getElementById('reassign-priority').textContent = currentPriority.charAt(0).toUpperCase() + currentPriority.slice(1);
    document.getElementById('reassign-client').textContent = currentTicketData.clientName;

    const technicianModal = new bootstrap.Modal(document.getElementById('technicianChangeModal'));
    technicianModal.show();
  }

  // Handle confirmation buttons (for priority change, if still used)
  document.getElementById('confirm-priority-change').addEventListener('click', function() {
    const currentTechnician = document.getElementById('edit-technician').value;
    const currentTechnicianText = document.getElementById('edit-technician').selectedOptions[0].text;
    const technicianChanged = currentTechnician !== originalTechnician;

    bootstrap.Modal.getInstance(document.getElementById('priorityChangeModal')).hide();

    if (technicianChanged) {
      // This part should ideally be handled by the new reassign modal
      showTechnicianChangeModal(currentTechnician, currentTechnicianText, document.getElementById('edit-priority').value);
    } else {
      document.getElementById('edit-ticket-form').submit();
    }
  });

  // This button is now largely redundant if reassignTicketModal is used
  document.getElementById('confirm-technician-change').addEventListener('click', function() {
    bootstrap.Modal.getInstance(document.getElementById('technicianChangeModal')).hide();
    document.getElementById('edit-ticket-form').submit();
  });

  // Handle Approve and Reject Modals with Validation
  const approveModal = document.getElementById('approveTicketModal');
  const rejectModal = document.getElementById('rejectTicketModal');
  const rejectButton = document.getElementById('reject-button');
  let currentTicketId = '';
  let currentTicketTitle = '';

  // Handle Approve Modal from dropdown
  document.querySelectorAll('.review-ticket').forEach(link => {
    link.addEventListener('click', function (event) {
      const button = event.currentTarget;
      const form = document.getElementById('approve-ticket-form');

      currentTicketId = button.getAttribute('data-id');
      currentTicketTitle = button.getAttribute('data-title');

      form.action = form.action.replace(/\/\d+\/?$/, `/${currentTicketId}/`);
      document.getElementById('approve-ticket-id').value = currentTicketId;

      document.getElementById('approve-title').value = button.getAttribute('data-title');
      document.getElementById('approve-description').value = button.getAttribute('data-description');
      document.getElementById('approve-creator').value = button.getAttribute('data-creator');
      document.getElementById('approve-technician').value = button.getAttribute('data-technician');
      document.getElementById('approve-priority').value = button.getAttribute('data-priority');
      document.getElementById('approve-deadline').value = button.getAttribute('data-deadline');
      document.getElementById('approve-client').value = button.getAttribute('data-client');
    });
  });

  // Handle reject button click with validation
  if (rejectButton) {
    rejectButton.addEventListener('click', function() {
      const issueDescription = document.getElementById('issue_description').value.trim();
      const solution = document.getElementById('solution').value.trim();

      if (!issueDescription || !solution) {
        alert('Please fill in the Issue Description and Solution fields before rejecting the ticket.');
        return false;
      }

      const rejectModalInstance = new bootstrap.Modal(rejectModal);
      rejectModalInstance.show();
    });
  }

  if (rejectModal) {
    rejectModal.addEventListener('show.bs.modal', function() {
      const form = document.getElementById('reject-ticket-form');

      form.action = form.action.replace(/\/\d+\/?$/, `/${currentTicketId}/`);

      document.getElementById('reject-ticket-id').value = currentTicketId;
      document.getElementById('reject-ticket-title').textContent = currentTicketTitle;

      document.getElementById('rejection-reason').value = '';

      const approveModalInstance = bootstrap.Modal.getInstance(approveModal);
      if (approveModalInstance) {
        approveModalInstance.hide();
      }
    });

    document.getElementById('reject-ticket-form').addEventListener('submit', function(e) {
      const reason = document.getElementById('rejection-reason').value.trim();
      if (!reason) {
        e.preventDefault();
        alert('Please provide a reason for rejecting the ticket.');
        return false;
      }
    });
  }
  // New script for Ticket Configuration Profiles
  // Move these functions outside the DOMContentLoaded or make sure they're accessible
  function showProfileForm(isEdit = false, profileData = {}) {
    console.log('admin.js: showProfileForm called. isEdit:', isEdit, 'profileData:', profileData);
    const profileForm = document.getElementById('profileForm');
    const showFormBtn = document.getElementById('showFormBtn');
    const formTitle = document.getElementById('formTitle');
    const profileIdInput = document.getElementById('profileIdInput');
    const ticketConfigForm = document.getElementById('ticketConfigForm');

    if (profileForm) {
        profileForm.classList.remove('d-none');
        profileForm.style.display = 'block'; // Ensure it's displayed
        console.log('admin.js: profileForm display updated.');
    }
    if (showFormBtn) {
        showFormBtn.classList.add('d-none');
    }
    if (isEdit) {
        formTitle.textContent = 'Edit Ticket Configuration Profile';
        profileIdInput.value = profileData.profileId;
        // Set all other form values...
        ticketConfigForm.elements['name'].value = profileData.profileName;
        ticketConfigForm.elements['default_priority'].value = profileData.defaultPriority;
        ticketConfigForm.elements['default_status'].value = profileData.defaultStatus;
        ticketConfigForm.elements['auto_assignment_rules'].value = profileData.autoAssignmentRules;
        ticketConfigForm.elements['automatic_reassignment_settings'].value = profileData.automaticReassignmentSettings;
        ticketConfigForm.elements['is_active'].checked = profileData.isActive === 'True';
        ticketConfigForm.elements['pending_color'].value = profileData.pendingColor;
        ticketConfigForm.elements['pending_approval_color'].value = profileData.pendingApprovalColor;
        ticketConfigForm.elements['completed_color'].value = profileData.completedColor;
        ticketConfigForm.elements['rejected_color'].value = profileData.rejectedColor;
    } else {
        formTitle.textContent = 'Add New Ticket Configuration Profile';
        profileIdInput.value = '';
        ticketConfigForm.reset();
        // Set default colors
        ticketConfigForm.elements['pending_color'].value = '#FFC107';
        ticketConfigForm.elements['pending_approval_color'].value = '#FF9800';
        ticketConfigForm.elements['completed_color'].value = '#4CAF50';
        ticketConfigForm.elements['rejected_color'].value = '#F44336';
    }
  }

  function hideProfileForm() {
    const profileForm = document.getElementById('profileForm');
    const showFormBtn = document.getElementById('showFormBtn');
    
    if (profileForm) {
        profileForm.classList.add('d-none');
        profileForm.style.display = 'none'; // Ensure it's hidden
    }
    if (showFormBtn) {
        showFormBtn.classList.remove('d-none');
    }
  }

  // Initially hide the profile form
  const profileForm = document.getElementById('profileForm');
  if (profileForm) {
    profileForm.classList.add('d-none');
  }

  // Simplified evip config
  // ent listeners
  const showFormBtn = document.getElementById('showFormBtn');
  const cancelFormBtn = document.getElementById('cancelFormBtn');

  if (showFormBtn) {
      showFormBtn.addEventListener('click', function() {
          console.log('Add New Profile button clicked');
          showProfileForm(false);
      });
  }

  if (cancelFormBtn) {
      cancelFormBtn.addEventListener('click', function() {
          hideProfileForm();
      });
  }

  // Edit buttons
  document.querySelectorAll('.edit-profile-btn').forEach(button => {
      button.addEventListener('click', function() {
          showProfileForm(true, this.dataset);
      });
  });

  // Toggle switch functionality for various settings
  document.querySelectorAll('.form-check-input[type="checkbox"]').forEach(switchEl => {
    switchEl.addEventListener('change', function() {
      const statusBadge = this.closest('.form-switch').nextElementSibling;
      if (statusBadge) { // Ensure statusBadge exists before manipulating
        let text = '';
        let className = 'status-badge';
        let icon = '';

        if (this.name === 'comments_public_by_default' || this.id === 'commentVisibilityToggle') {
          if (this.checked) {
            text = 'Public';
            className += ' badge-active';
            icon = '<i class="fas fa-check-circle"></i>';
          } else {
            text = 'Private';
            className += ' badge-disabled';
            icon = '<i class="fas fa-times-circle"></i>';
          }
        } else {
          if (this.checked) {
            text = 'Enabled';
            className += ' badge-active';
            icon = '<i class="fas fa-check-circle"></i>';
          } else {
            text = 'Disabled';
            className += ' badge-disabled';
            icon = '<i class="fas fa-times-circle"></i>';
          }
        }
        statusBadge.className = className;
        statusBadge.innerHTML = `${icon} ${text}`;
      }
    });
  });

  // Notification method selection
  document.querySelectorAll('.method-card').forEach(card => {
    card.addEventListener('click', function() {
      document.querySelectorAll('.method-card').forEach(c => {
        c.classList.remove('active');
      });
      this.classList.add('active');
      
      // Update the hidden select element's value
      const selectedMethod = this.getAttribute('data-method');
      const globalNotificationMethodSelect = document.querySelector('select[name="global_notification_method"]');
      if (globalNotificationMethodSelect) {
        globalNotificationMethodSelect.value = selectedMethod;
      }
    });
  });

  // Set initial active state for notification method based on current value
  const initialGlobalNotificationMethod = document.querySelector('select[name="global_notification_method"]').value;
  if (initialGlobalNotificationMethod) {
    const initialActiveCard = document.querySelector(`.method-card[data-method="${initialGlobalNotificationMethod}"]`);
    if (initialActiveCard) {
      initialActiveCard.classList.add('active');
    }
  }

  // Generic Save button functionality for all settings forms
  document.querySelectorAll('.btn-save').forEach(saveBtn => {
    saveBtn.addEventListener('click', function(event) {
      event.preventDefault(); // Prevent default form submission for animation
      const form = this.closest('form');
      const originalText = this.innerHTML;
      this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving...';
      this.disabled = true;

      // Submit the form after a short delay to show animation
      setTimeout(() => {
        form.submit();
      }, 500); // Short delay before actual submission
    });
  });

  // Generic Cancel button functionality for all settings forms
  document.querySelectorAll('.cancel-button').forEach(cancelBtn => {
    cancelBtn.addEventListener('click', function() {
      const form = this.closest('form');
      if (form) {
        form.reset(); // Reset the form fields
        // For file inputs, clear the value if needed (as reset() might not clear file input)
        form.querySelectorAll('input[type="file"]').forEach(fileInput => {
          fileInput.value = '';
        });
        // For toggle switches, reset their visual state if they are not part of the form.reset()
        form.querySelectorAll('.form-check-input[type="checkbox"]').forEach(checkbox => {
          const statusBadge = checkbox.closest('.form-switch').nextElementSibling;
          if (statusBadge) {
            if (checkbox.checked) {
              statusBadge.innerHTML = '<i class="fas fa-check-circle"></i> Enabled';
              statusBadge.classList.add('badge-active');
              statusBadge.classList.remove('badge-disabled');
            } else {
              statusBadge.innerHTML = '<i class="fas fa-times-circle"></i> Disabled';
              statusBadge.classList.add('badge-disabled');
              statusBadge.classList.remove('badge-active');
            }
          }
        });
      }
      // Special handling for Ticket Configuration "Add New Profile" form
      if (this.id === 'cancelFormBtn') {
        hideProfileForm();
      }
    });
  });

  // Test button functionality for Notifications & Emails
  document.querySelectorAll('.test-btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.stopPropagation();
      const originalText = this.innerHTML;
      const originalClasses = this.className;
      this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Testing...';
      this.disabled = true;
      this.classList.remove('btn-info', 'btn-danger', 'btn-success');
      this.classList.add('btn-secondary');

      // Get CSRF token
      const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

      fetch('/admin/settings/test-smtp-connection/', {
        method: 'POST',
        headers: {
          'X-CSRFToken': csrfToken,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({}) // No data needed for this test, but POST requires a body
      })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          this.innerHTML = '<i class="fas fa-check"></i> Test Successful';
          this.classList.remove('btn-secondary');
          this.classList.add('btn-success');
          showToast('SMTP Test Successful: ' + data.message, 'success'); // Use toast for success
        } else {
          this.innerHTML = '<i class="fas fa-times"></i> Test Failed';
          this.classList.remove('btn-secondary');
          this.classList.add('btn-danger');
          console.error('SMTP Test Failed:', data.message);
          showToast('SMTP Test Failed: ' + data.message, 'danger'); // Use toast for failure
        }
      })
      .catch(error => {
        this.innerHTML = '<i class="fas fa-times"></i> Test Failed';
        this.classList.remove('btn-secondary');
        this.classList.add('btn-danger');
        console.error('Error during SMTP test:', error);
        showToast('An unexpected error occurred during SMTP test. Check console for details.', 'danger'); // Use toast for unexpected errors
      })
      .finally(() => {
        this.disabled = false;
        setTimeout(() => {
          this.innerHTML = originalText;
          this.className = originalClasses; // Revert to original classes
        }, 5000); // Display result for 5 seconds
      });
    });
  });

  // SMTP Password Visibility Toggle
  const smtpPasswordField = document.getElementById('id_smtp_password');
  const toggleSmtpPasswordVisibilityBtn = document.getElementById('toggleSmtpPasswordVisibility');
  const clearSmtpPasswordBtn = document.getElementById('clearSmtpPassword');
  const eyeIcon = toggleSmtpPasswordVisibilityBtn ? toggleSmtpPasswordVisibilityBtn.querySelector('i') : null;

  console.log('admin.js: smtpPasswordField', smtpPasswordField);
  console.log('admin.js: toggleSmtpPasswordVisibilityBtn', toggleSmtpPasswordVisibilityBtn);
  console.log('admin.js: eyeIcon', eyeIcon);

  // Toggle password visibility
  if (toggleSmtpPasswordVisibilityBtn && eyeIcon && smtpPasswordField) {
      toggleSmtpPasswordVisibilityBtn.addEventListener('click', function() {
          console.log('Toggle SMTP Password Visibility button clicked!'); // Added for debugging
          if (smtpPasswordField.type === 'password') {
              smtpPasswordField.type = 'text';
              eyeIcon.classList.remove('fa-eye');
              eyeIcon.classList.add('fa-eye-slash');
          } else {
              smtpPasswordField.type = 'password';
              eyeIcon.classList.remove('fa-eye-slash');
              eyeIcon.classList.add('fa-eye');
          }
      });
  }

  // Clear password functionality
  if (clearSmtpPasswordBtn && smtpPasswordField && eyeIcon) {
      clearSmtpPasswordBtn.addEventListener('click', function() {
          smtpPasswordField.value = '';
          smtpPasswordField.placeholder = 'Enter new password';
          smtpPasswordField.focus();
          // Remove the data-has-value attribute as the password is now cleared
          smtpPasswordField.removeAttribute('data-has-value');
          clearSmtpPasswordBtn.style.display = 'none';
          // Ensure it's a password field after clearing
          smtpPasswordField.type = 'password';
          eyeIcon.classList.remove('fa-eye-slash');
          eyeIcon.classList.add('fa-eye');
      });
  }

  // If the user types, assume they want to change the password and remove the clear button
  if (smtpPasswordField && clearSmtpPasswordBtn) {
      smtpPasswordField.addEventListener('input', function() {
          // If the field had a pre-existing value (indicated by data-has-value) and the user starts typing,
          // remove the data-has-value and hide the clear button.
          if (this.hasAttribute('data-has-value') && this.value !== '') {
              this.removeAttribute('data-has-value');
              clearSmtpPasswordBtn.style.display = 'none';
          }
      });
  }

});
