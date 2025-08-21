document.addEventListener("DOMContentLoaded", function () {
  console.log("scripts.js loaded and DOMContentLoaded fired."); // Debugging line

  // Removed automatic toast initialization to prevent unintended display.
  // Specific toasts are now handled by custom logic in base.html.








































































































  // Handle ticket detail view
  const detailButtons = document.querySelectorAll(".view-details-btn");

  detailButtons.forEach(btn => {
    btn.addEventListener("click", function () {
      const ticketId = this.getAttribute("data-id");

      fetch(`/employee/ticket/${ticketId}/json/`)
        .then(response => response.json())
        .then(data => {
          console.log("Ticket data received:", data); // Debugging log
          const modalContent = document.getElementById("ticketDetailContent");

          let html = `
            <p><strong>Title:</strong> ${data.title}</p>
            <p><strong>Description:</strong> ${data.description}</p>
            <p><strong>Client:</strong> ${data.client}</p>
            <p><strong>Priority:</strong> ${data.priority}</p>
            <p><strong>Status:</strong> ${data.status}</p>
            <p><strong>Created At:</strong> ${data.created_at}</p>
          `;

          if (data.status === "completed" || data.status === "pending_approval") {
            html += `
              <p><strong>Issue Description:</strong> ${data.issue_description || 'N/A'}</p>
              <p><strong>Solution:</strong> ${data.solution || 'N/A'}</p>
              ${data.signoff_attachment ? `<p><strong>Signoff File:</strong> ${data.signoff_attachment}</p>` : ''}
            `;
          } else if (data.status === "pending" || data.status === "in_progress") { // Only show form for these statuses
            html += `
              <form method="POST" enctype="multipart/form-data" id="completeTicketForm">
                <div class="mb-3">
                  <label class="form-label">Issue Description</label>
                  <textarea name="issue_description" class="form-control" required></textarea>
                </div>
                <div class="mb-3">
                  <label class="form-label">Solution</label>
                  <textarea name="solution" class="form-control" required></textarea>
                </div>
                <div class="mb-3">
                  <label class="form-label">Signoff Attachment</label>
                  <input type="file" name="signoff_attachment" class="form-control">
                </div>
                <input type="hidden" name="ticket_id" value="${data.id}">
                <div class="d-flex justify-content-end gap-2 mt-3">
                  <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                  <button type="submit" class="btn btn-success">Complete</button>
                </div>
              </form>
            `;
          }
          // No else block means nothing is added if status is not completed, pending_approval, pending, or in_progress

          modalContent.innerHTML = html;

          // Rebind form submission inside modal
          const completeForm = document.getElementById("completeTicketForm");
          if (completeForm) {
            completeForm.addEventListener("submit", function (e) {
              e.preventDefault();
              const formData = new FormData(completeForm);

              fetch("/employee/ticket/complete/", {
                method: "POST",
                body: formData,
                headers: {
                  "X-CSRFToken": getCookie("csrftoken")
                }
              })
                .then(response => response.json())
                .then(data => {
                  const modalEl = document.getElementById("ticketDetailModal");
                  const modalInstance = bootstrap.Modal.getInstance(modalEl);
                  if (modalInstance) modalInstance.hide();

                  // Show flash message
                  if (data.message) {
                    const toastContainer = document.querySelector('.position-fixed.top-0.start-50.translate-middle-x.p-3');
                    const newToast = document.createElement('div');
                    newToast.className = `toast align-items-center text-white bg-${data.message.includes('success') ? 'success' : 'danger'} border-0`;
                    newToast.setAttribute('role', 'alert');
                    newToast.setAttribute('aria-live', 'assertive');
                    newToast.setAttribute('aria-atomic', 'true');
                    newToast.setAttribute('data-bs-delay', '3000');
                    newToast.setAttribute('data-bs-autohide', 'true');
                    newToast.innerHTML = `
                      <div class="d-flex">
                        <div class="toast-body">
                          ${data.message}
                        </div>
                        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                      </div>
                    `;
                    toastContainer.appendChild(newToast);
                    new bootstrap.Toast(newToast).show();
                    modalEl.dataset.reloadAfterHide = 'true';
                  } else if (data.error) {
                    const toastContainer = document.querySelector('.position-fixed.top-0.start-50.translate-middle-x.p-3');
                    const newToast = document.createElement('div');
                    newToast.className = `toast align-items-center text-white bg-danger border-0`;
                    newToast.setAttribute('role', 'alert');
                    newToast.setAttribute('aria-live', 'assertive');
                    newToast.setAttribute('aria-atomic', 'true');
                    newToast.setAttribute('data-bs-delay', '3000');
                    newToast.setAttribute('data-bs-autohide', 'true');
                    newToast.innerHTML = `
                      <div class="d-flex">
                        <div class="toast-body">
                          ${data.error}
                        </div>
                        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                      </div>
                    `;
                    toastContainer.appendChild(newToast);
                    new bootstrap.Toast(newToast).show();
                  }
                })
                .catch(() => {
                  const toastContainer = document.querySelector('.position-fixed.top-0.start-50.translate-middle-x.p-3');
                  const newToast = document.createElement('div');
                  newToast.className = `toast align-items-center text-white bg-danger border-0`;
                  newToast.setAttribute('role', 'alert');
                  newToast.setAttribute('aria-live', 'assertive');
                  newToast.setAttribute('aria-atomic', 'true');
                  newToast.setAttribute('data-bs-delay', '3000');
                  newToast.setAttribute('data-bs-autohide', 'true');
                  newToast.innerHTML = `
                    <div class="d-flex">
                      <div class="toast-body">
                        Something went wrong
                      </div>
                      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                    </div>
                  `;
                  toastContainer.appendChild(newToast);
                  new bootstrap.Toast(newToast).show();
                });
            });
          }
        });
    });
  });

  // CSRF token helper
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie) {
      document.cookie.split(";").forEach(cookie => {
        const trimmed = cookie.trim();
        if (trimmed.startsWith(name + "=")) {
          cookieValue = decodeURIComponent(trimmed.substring(name.length + 1));
        }
      });
    }
    return cookieValue;
  }

  // Sidebar toggle logic
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const mainContent = document.getElementById('mainContent');

  if (sidebarToggle && sidebar && mainContent) {
    sidebarToggle.addEventListener('click', function () {
      sidebar.classList.toggle('collapsed');
      mainContent.classList.toggle('collapsed');
    });
  }

  // Initialize tooltips
  const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
  const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl)
  })

  // Email setting toggle logic
  const enableEmail = document.getElementById('enableEmail');
  const notifyAssignment = document.getElementById('notifyAssignment');
  const notifyCompletion = document.getElementById('notifyCompletion');

  if (enableEmail && notifyAssignment && notifyCompletion) {
    enableEmail.addEventListener('change', function () {
      const checked = this.checked;
      notifyAssignment.checked = checked;
      notifyCompletion.checked = checked;
    });
  }

  // Fix for modal backdrop interaction issues
  document.querySelectorAll('.modal').forEach(modalEl => {
    modalEl.addEventListener('shown.bs.modal', function () {
      document.body.classList.add('modal-open');
      document.body.style.overflow = 'hidden';
      document.body.style.paddingRight = '0px'; // Prevent content shift
    });

    modalEl.addEventListener('hidden.bs.modal', function () {
      const openModals = document.querySelectorAll('.modal.show');
      if (openModals.length === 0) {
        document.body.classList.remove('modal-open');
        document.body.style.overflow = '';
        document.body.style.paddingRight = '';
      }

      // Check if this modal was marked for reload after hide
      if (modalEl.id === 'ticketDetailModal' && modalEl.dataset.reloadAfterHide === 'true') {
        delete modalEl.dataset.reloadAfterHide; // Clean up the flag
        window.location.reload();
      }
    });
  });

  // Highlight and scroll to ticket logic for tickets page
  const urlParams = new URLSearchParams(window.location.search);
  const highlightTicketId = urlParams.get('highlight_ticket');

  if (highlightTicketId) {
      const ticketLink = document.querySelector(`a[href$="/employee/ticket/${highlightTicketId}/"].ticket-link`);
      if (ticketLink) {
          const ticketRow = ticketLink.closest('tr');
          if (ticketRow) {
              // Scroll to the ticket row
              ticketRow.scrollIntoView({ behavior: 'smooth', block: 'center' });

              console.log("Applying highlight-row to row for ticket ID:", highlightTicketId); // Debugging log
              // Add a blinking effect
              ticketRow.classList.add('highlight-row');

              // Remove the blinking effect after a few seconds
              setTimeout(() => {
                  ticketRow.classList.remove('highlight-row');
              }, 5000); // Keep duration at 5 seconds for consistency with original request
          }
      }
  }

  // Toggle password visibility
  document.querySelectorAll('.toggle-password').forEach(button => {
    button.addEventListener('click', function() {
      const targetId = this.dataset.target;
      const passwordInput = document.getElementById(targetId);
      const icon = this.querySelector('i');

      if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        icon.classList.remove('fa-eye');
        icon.classList.add('fa-eye-slash');
      } else {
        passwordInput.type = 'password';
        icon.classList.remove('fa-eye-slash');
        icon.classList.add('fa-eye');
      }
    });
  });
});
