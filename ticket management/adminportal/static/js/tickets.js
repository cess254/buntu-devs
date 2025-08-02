

// Handle View and Reassign buttons
document.addEventListener('DOMContentLoaded', function () {
  // View Ticket
      document.querySelectorAll('.view-ticket').forEach(link => {
        link.addEventListener('click', function () {
          document.getElementById('view-title').textContent = this.dataset.title;
          document.getElementById('view-status').textContent = this.dataset.status.replace(/_/g, ' ').split(' ').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ');
          document.getElementById('view-description').textContent = this.dataset.description;
          document.getElementById('view-creator').textContent = this.dataset.creator;
          document.getElementById('view-client').textContent = this.dataset.client;
          document.getElementById('view-deadline').textContent = this.dataset.deadline || 'No deadline set';
          document.getElementById('view-issue-description').textContent = this.dataset.issueDescription || 'N/A';
          document.getElementById('view-solution').textContent = this.dataset.solution || 'N/A';
          
          const signoffAttachmentDiv = document.getElementById('view-signoff-attachment');
          if (this.dataset.signoffAttachment) {
            signoffAttachmentDiv.innerHTML = `<a href="${this.dataset.signoffAttachment}" target="_blank" class="btn btn-sm btn-outline-primary"><i class="bi bi-file-earmark-arrow-down me-1"></i>View Attachment</a>`;
          } else {
            signoffAttachmentDiv.innerHTML = '<span class="text-muted">No attachment</span>';
          }
        });
      });

  // Reassign Ticket (uses the same modal as Edit)
  document.querySelectorAll('.reassign-ticket').forEach(link => {
    link.addEventListener('click', function (event) {
      // Populate the new reassign modal
      const button = event.currentTarget;
      document.getElementById('reassign-ticket-id').value = button.getAttribute('data-id');
      document.getElementById('reassign-modal-ticket-title').textContent = `#${button.getAttribute('data-id')} - ${button.getAttribute('data-title')}`;
      document.getElementById('reassign-current-technician-id').value = button.getAttribute('data-technician');
      document.getElementById('reassign-current-technician-name').textContent = button.getAttribute('data-technician-name') || 'Unassigned';
      
      // Pre-select the current technician in the new technician dropdown
      const newTechnicianSelect = document.getElementById('new-technician-select');
      newTechnicianSelect.value = button.getAttribute('data-technician');

      // Clear any previous error messages
      document.getElementById('reassign-error-message').classList.add('d-none');
      document.getElementById('reassign-error-message').textContent = '';

      const reassignModalElement = document.getElementById('reassignTicketModal');
      if (reassignModalElement) {
        const reassignModal = new bootstrap.Modal(reassignModalElement);
        console.log('Reassign modal object created:', reassignModal);
        reassignModal.show();
      } else {
        console.error('ReassignTicketModal element not found!');
      }
    });
  });

  // Handle Reassign Ticket form submission
  const reassignForm = document.getElementById('reassign-ticket-form');
  if (reassignForm) {
    reassignForm.addEventListener('submit', function(event) {
      event.preventDefault(); // Prevent default form submission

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
          // Store data to be used after modal closes
          window.reassignedTicketId = ticketId;
          window.reassignedCurrentTechnicianName = currentTechnicianName; // Store current technician name
          window.reassignedNewTechnicianName = newTechnicianName;
          window.reassignedNewTechnicianId = newTechnicianId;
          window.reassignSuccess = true; // Flag for success

          // Close modal
          bootstrap.Modal.getInstance(document.getElementById('reassignTicketModal')).hide();

        } else {
          // Keep modal open and display error message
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

});

// Handle Approve and Reject Modals with Validation
document.addEventListener('DOMContentLoaded', function () {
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
      
      // Populate employee-submitted fields
      document.getElementById('issue_description').value = button.getAttribute('data-issue-description') || 'N/A';
      document.getElementById('solution').value = button.getAttribute('data-solution') || 'N/A';
      
      const approveSignoffAttachmentDiv = document.getElementById('approve-signoff-attachment');
      if (button.getAttribute('data-signoff-attachment')) {
        const attachmentUrl = button.getAttribute('data-signoff-attachment');
        approveSignoffAttachmentDiv.innerHTML = `<a href="${attachmentUrl}" target="_blank" class="btn btn-sm btn-outline-primary"><i class="bi bi-file-earmark-arrow-down me-1"></i>View Attachment</a>`;
      } else {
        approveSignoffAttachmentDiv.innerHTML = '<span class="text-muted">No attachment</span>';
      }
    });
  });

  // Handle reject button click (no validation needed for issue/solution as they are readonly)
  if (rejectButton) {
    rejectButton.addEventListener('click', function() {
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
});

// Handle assign ticket button click
const assignButtons = document.querySelectorAll(".assign-ticket-btn");
assignButtons.forEach(btn => {
  btn.addEventListener("click", function () {
    const ticketId = this.getAttribute("data-id");
    const ticketTitle = this.getAttribute("data-title");
    document.getElementById("assignTicketId").value = ticketId;
    document.getElementById("assignModalTicketTitle").textContent = ticketTitle;
  });
});

// Handle the reassignTicketModal hidden event to show the toast
const reassignTicketModalElement = document.getElementById('reassignTicketModal');
if (reassignTicketModalElement) {
  reassignTicketModalElement.addEventListener('hidden.bs.modal', function () {
    // Remove any lingering backdrops
    const backdrops = document.querySelectorAll('.modal-backdrop');
    backdrops.forEach(backdrop => backdrop.remove());

    if (window.reassignSuccess) {
      // Construct the specific success message
      const successMessage = `Ticket #${window.reassignedTicketId} has been reassigned from ${window.reassignedCurrentTechnicianName} to ${window.reassignedNewTechnicianName}.`;

      // Optionally update the ticket row inline
      const ticketId = window.reassignedTicketId;
      const ticketLink = document.querySelector(`a.view-ticket[data-id="${ticketId}"]`);
      let ticketRow = null;
      if (ticketLink) {
        ticketRow = ticketLink.closest('tr.clickable-row');
      }

      if (ticketRow) {
        // Find the cell containing the technician's name. Assuming it's the 6th column (index 5)
        // based on the tickets.html structure: Checkbox, ID, Title, Status, Priority, Technician, Assigned To, Client, Created At, Deadline, Actions
        const technicianCell = ticketRow.querySelector('td:nth-child(6)'); 
        if (technicianCell) {
          technicianCell.textContent = window.reassignedNewTechnicianName;
        }

        // Update data-technician and data-technician-name on the reassign button for future reassignments
        // The reassign button is in the 7th column ("Assigned To") of the same row
        const reassignButton = ticketRow.querySelector('.reassign-ticket');
        if (reassignButton) {
          reassignButton.setAttribute('data-technician', window.reassignedNewTechnicianId);
          reassignButton.setAttribute('data-technician-name', window.reassignedNewTechnicianName);
        }
      }

      // Show toast
      const toastContainer = document.getElementById('toast-container-fixed');
      if (toastContainer) {
        const toastHtml = `
          <div class="toast align-items-center text-white bg-success border-0" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="d-flex">
              <div class="toast-body">
                ${successMessage}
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
      } else {
        console.error('Toast container #toast-container-fixed not found!');
      }
      // Clear the stored data and flag
      delete window.reassignSuccess;
      delete window.reassignedTicketId;
      delete window.reassignedCurrentTechnicianName;
      delete window.reassignedNewTechnicianName;
      delete window.reassignedNewTechnicianId;
    }
  });
}

// Ensure other modal backdrops are removed when modals are hidden
document.querySelectorAll('.modal:not(#reassignTicketModal)').forEach(modalElement => {
  modalElement.addEventListener('hidden.bs.modal', function () {
    const backdrops = document.querySelectorAll('.modal-backdrop');
    backdrops.forEach(backdrop => backdrop.remove());
  });
});

// Select All Checkbox functionality
document.addEventListener('DOMContentLoaded', function() {
  const selectAllCheckbox = document.getElementById('select-all-tickets');
  const ticketCheckboxes = document.querySelectorAll('.ticket-checkbox');
  const bulkActionGoButton = document.getElementById('bulk-action-go');
  const selectedTicketsCountSpan = document.getElementById('selected-tickets-count');
  const bulkActionSelect = document.getElementById('bulk-action-select');
  const bulkActionForm = document.getElementById('bulk-action-form');

  function updateSelectedCount() {
    const checkedCount = document.querySelectorAll('.ticket-checkbox:checked').length;
    selectedTicketsCountSpan.textContent = `${checkedCount} of ${totalTicketsCountFromDjango} selected`;
    bulkActionGoButton.disabled = checkedCount === 0;
    // No need to reset dropdown value here, as it's now pre-selected in HTML
  }

  // Function to set the "Go" button's behavior based on selected action
  function setGoButtonBehavior() {
    const selectedAction = bulkActionSelect.value;
    if (selectedAction === 'assign') {
      bulkActionForm.action = "{% url 'adminportal:bulk_assign_tickets' %}";
      bulkActionGoButton.setAttribute('data-bs-toggle', 'modal');
      bulkActionGoButton.setAttribute('data-bs-target', '#bulkAssignTicketsModal');
      bulkActionGoButton.type = 'button'; // Change to button to prevent immediate form submission
    } else if (selectedAction === 'delete') {
      bulkActionForm.action = "{% url 'adminportal:bulk_delete_tickets' %}";
      bulkActionGoButton.removeAttribute('data-bs-toggle');
      bulkActionGoButton.removeAttribute('data-bs-target');
      bulkActionGoButton.type = 'button'; // Change to button for delete as well
    } else if (selectedAction === 'reassign_selected') {
      bulkActionForm.action = "{% url 'adminportal:bulk_reassign_tickets' %}";
      bulkActionGoButton.setAttribute('data-bs-toggle', 'modal');
      bulkActionGoButton.setAttribute('data-bs-target', '#bulkReassignTicketsModal');
      bulkActionGoButton.type = 'button'; // Change to button to prevent immediate form submission
    }
  }

  if (selectAllCheckbox) {
    selectAllCheckbox.addEventListener('change', function() {
      ticketCheckboxes.forEach(checkbox => {
        checkbox.checked = this.checked;
      });
      updateSelectedCount();
    });
  }

  ticketCheckboxes.forEach(checkbox => {
    checkbox.addEventListener('change', function() {
      if (!this.checked) {
        selectAllCheckbox.checked = false;
      } else {
        const allChecked = Array.from(ticketCheckboxes).every(cb => cb.checked);
        selectAllCheckbox.checked = allChecked;
      }
      updateSelectedCount();
    });
  });

  // Handle bulk action dropdown change
  if (bulkActionSelect) {
    bulkActionSelect.addEventListener('change', setGoButtonBehavior);
  }

  // Handle "Go" button click for bulk actions
  if (bulkActionGoButton) {
    bulkActionGoButton.addEventListener('click', function(event) {
      const selectedAction = bulkActionSelect.value;
      const selectedTicketIds = Array.from(document.querySelectorAll('.ticket-checkbox:checked')).map(cb => cb.value);

      if (selectedTicketIds.length === 0) {
        event.preventDefault(); // Prevent submission if no tickets are selected
        showToast('Please select at least one ticket to perform this action.', 'danger');
        return;
      }

      if (selectedAction === 'assign' || selectedAction === 'reassign_selected') {
        event.preventDefault(); // Prevent form submission for assign/reassign to allow validation

        fetch("{% url 'adminportal:validate_bulk_action' %}", {
          method: 'POST',
          headers: {
            'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            ticket_ids: selectedTicketIds,
            action_type: selectedAction
          })
        })
        .then(response => response.json())
        .then(data => {
          if (data.success) {
            if (selectedAction === 'assign') {
              document.getElementById('bulkAssignTicketIds').value = JSON.stringify(selectedTicketIds);
              document.getElementById('bulkAssignCount').textContent = selectedTicketIds.length;
              const bulkAssignModal = new bootstrap.Modal(document.getElementById('bulkAssignTicketsModal'));
              bulkAssignModal.show();
            } else if (selectedAction === 'reassign_selected') {
              document.getElementById('bulkReassignTicketIds').value = JSON.stringify(selectedTicketIds);
              document.getElementById('bulkReassignCount').textContent = selectedTicketIds.length;
              const bulkReassignModal = new bootstrap.Modal(document.getElementById('bulkReassignTicketsModal'));
              bulkReassignModal.show();
            }
          } else {
            showToast(data.message, 'danger');
          }
        })
        .catch(error => {
          console.error('Error during bulk action validation:', error);
          showToast('An unexpected error occurred during validation. Please try again.', 'danger');
        });
      } else if (selectedAction === 'delete') {
        event.preventDefault(); // Prevent default form submission for delete to show modal
        document.getElementById('bulkDeleteTicketIds').value = JSON.stringify(selectedTicketIds); // Populate hidden input
        document.getElementById('delete-count').textContent = selectedTicketIds.length;
        const deleteModal = new bootstrap.Modal(document.getElementById('deleteConfirmationModal'));
        deleteModal.show();
      } else {
        // This block should ideally not be hit if 'assign' is always selected by default
        event.preventDefault(); // Prevent submission if no action is selected
        showToast('Please select a valid action.', 'danger');
      }
    });
  }

  // Handle confirmation for deleting tickets
  const confirmDeleteTicketsBtn = document.getElementById('confirm-delete-tickets');
  if (confirmDeleteTicketsBtn) {
    confirmDeleteTicketsBtn.addEventListener('click', function() {
      const selectedTicketIds = JSON.parse(document.getElementById('bulkDeleteTicketIds').value);
      const deleteUrl = document.getElementById('bulk-action-form').getAttribute('data-delete-url');
      const deleteModal = bootstrap.Modal.getInstance(document.getElementById('deleteConfirmationModal'));

      fetch(deleteUrl, {
        method: 'POST',
        headers: {
          'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ ticket_ids: selectedTicketIds })
      })
      .then(response => {
        if (!response.ok) {
          return response.json().then(errorData => {
            throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
          }).catch(() => {
            throw new Error(`HTTP error! status: ${response.status}`);
          });
        }
        return response.json();
      })
      .then(data => {
        if (data.success) {
          // Close the modal
          if (deleteModal) {
            deleteModal.hide();
          }
          // Store success message in sessionStorage before reloading
          sessionStorage.setItem('bulkDeleteSuccessMessage', data.message);
          location.reload(); // Reload the page to reflect the deletion
        } else {
          // This block should ideally not be reached if response.ok is checked,
          // unless the backend explicitly sends success: false with a 200 OK.
          if (deleteModal) {
            deleteModal.hide();
          }
          showToast(data.message || 'An error occurred during deletion.', 'danger');
          console.error('Bulk delete failed:', data.message);
        }
      })
      .catch(error => {
        // Close the modal and show a generic error
        if (deleteModal) {
          deleteModal.hide();
        }
        showToast(error.message || 'An unexpected error occurred. Please try again.', 'danger');
        console.error('Error during bulk delete fetch:', error);
      });
    });
  }

  // Handle Bulk Assign Tickets form submission
  const bulkAssignTicketsForm = document.getElementById('bulkAssignTicketsForm');
  if (bulkAssignTicketsForm) {
    bulkAssignTicketsForm.addEventListener('submit', function(event) {
      event.preventDefault(); // Prevent default form submission

      const ticketIds = JSON.parse(document.getElementById('bulkAssignTicketIds').value);
      const employeeId = document.getElementById('bulkEmployeeSelect').value;
      const employeeName = document.getElementById('bulkEmployeeSelect').selectedOptions[0].text;
      const errorMessageDiv = document.getElementById('bulk-assign-error-message');

      if (!employeeId) {
        errorMessageDiv.textContent = 'Please select an employee to assign the tickets to.';
        errorMessageDiv.classList.remove('d-none');
        return;
      }

      fetch(bulkAssignTicketsForm.action, {
        method: 'POST',
        headers: {
          'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ticket_ids: ticketIds,
          employee_id: employeeId
        })
      })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          // Store data to be used after modal closes
          window.bulkAssignSuccess = true;
          window.bulkAssignedCount = ticketIds.length;
          window.bulkAssignedEmployeeName = employeeName;

          // Close modal
          bootstrap.Modal.getInstance(document.getElementById('bulkAssignTicketsModal')).hide();

          // Optionally, refresh the page or update table rows
          location.reload(); // Simple refresh for now
        } else {
          errorMessageDiv.textContent = data.message || 'Unable to bulk assign tickets. Please try again.';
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

  // Handle Bulk Reassign Tickets form submission
  const bulkReassignTicketsForm = document.getElementById('bulkReassignTicketsForm');
  if (bulkReassignTicketsForm) {
    bulkReassignTicketsForm.addEventListener('submit', function(event) {
      event.preventDefault(); // Prevent default form submission

      const ticketIds = JSON.parse(document.getElementById('bulkReassignTicketIds').value);
      const employeeId = document.getElementById('bulkReassignEmployeeSelect').value;
      const employeeName = document.getElementById('bulkReassignEmployeeSelect').selectedOptions[0].text;
      const errorMessageDiv = document.getElementById('bulk-reassign-error-message');

      if (!employeeId) {
        errorMessageDiv.textContent = 'Please select an employee to reassign the tickets to.';
        errorMessageDiv.classList.remove('d-none');
        return;
      }

      fetch(bulkReassignTicketsForm.action, {
        method: 'POST',
        headers: {
          'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ticket_ids: ticketIds,
          employee_id: employeeId
        })
      })
      .then(response => response.json())
      .then(data => {
        if (data.success) {
          // Store data to be used after modal closes
          window.bulkReassignSuccess = true;
          window.bulkReassignedCount = ticketIds.length;
          window.bulkReassignedEmployeeName = employeeName;

          // Close modal
          bootstrap.Modal.getInstance(document.getElementById('bulkReassignTicketsModal')).hide();

          // Optionally, refresh the page or update table rows
          location.reload(); // Simple refresh for now
        } else {
          errorMessageDiv.textContent = data.message || 'Unable to bulk reassign tickets. Please try again.';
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

  // Handle the bulkAssignTicketsModal hidden event to show the toast
  const bulkAssignTicketsModalElement = document.getElementById('bulkAssignTicketsModal');
  if (bulkAssignTicketsModalElement) {
    bulkAssignTicketsModalElement.addEventListener('hidden.bs.modal', function () {
      const backdrops = document.querySelectorAll('.modal-backdrop');
      backdrops.forEach(backdrop => backdrop.remove());

      if (window.bulkAssignSuccess) {
        const successMessage = `${window.bulkAssignedCount} tickets have been successfully assigned to ${window.bulkAssignedEmployeeName}.`;
        const toastContainer = document.getElementById('toast-container-fixed');
        if (toastContainer) {
          const toastHtml = `
            <div class="toast align-items-center text-white bg-success border-0" role="alert" aria-live="assertive" aria-atomic="true">
              <div class="d-flex">
                <div class="toast-body">
                  ${successMessage}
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
        } else {
          console.error('Toast container #toast-container-fixed not found!');
        }
        delete window.bulkAssignSuccess;
        delete window.bulkAssignedCount;
        delete window.bulkAssignedEmployeeName;
      }
    });
  }

  // Handle the bulkReassignTicketsModal hidden event to show the toast
  const bulkReassignTicketsModalElement = document.getElementById('bulkReassignTicketsModal');
  if (bulkReassignTicketsModalElement) {
    bulkReassignTicketsModalElement.addEventListener('hidden.bs.modal', function () {
      const backdrops = document.querySelectorAll('.modal-backdrop');
      backdrops.forEach(backdrop => backdrop.remove());

      if (window.bulkReassignSuccess) {
        const successMessage = `${window.bulkReassignedCount} tickets have been successfully reassigned to ${window.bulkReassignedEmployeeName}.`;
        const toastContainer = document.getElementById('toast-container-fixed');
        if (toastContainer) {
          const toastHtml = `
            <div class="toast align-items-center text-white bg-success border-0" role="alert" aria-live="assertive" aria-atomic="true">
              <div class="d-flex">
                <div class="toast-body">
                  ${successMessage}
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
        } else {
          console.error('Toast container #toast-container-fixed not found!');
        }
        delete window.bulkReassignSuccess;
        delete window.bulkReassignedCount;
        delete window.bulkReassignedEmployeeName;
      }
    });
  }

  // Initial setup on page load
  setGoButtonBehavior(); // Set initial state of the Go button
  updateSelectedCount(); // Update selected count and disable/enable Go button
  
  // Explicitly trigger change event to ensure button behavior is set for default selected option
  if (bulkActionSelect) {
    bulkActionSelect.dispatchEvent(new Event('change'));
  }

  // Handle entries per page change
  const entriesPerPageSelect = document.getElementById('entries-per-page');
  if (entriesPerPageSelect) {
    entriesPerPageSelect.addEventListener('change', function() {
      const selectedValue = this.value;
      const currentUrl = new URL(window.location.href);
      currentUrl.searchParams.set('per_page', selectedValue);
      currentUrl.searchParams.set('page', 1); // Reset to first page when changing entries per page
      window.location.href = currentUrl.toString();
    });
  }

  // Check for bulk delete success message in sessionStorage after page load
  const bulkDeleteSuccessMessage = sessionStorage.getItem('bulkDeleteSuccessMessage');
  if (bulkDeleteSuccessMessage) {
    const toastContainer = document.getElementById('toast-container-fixed');
    if (toastContainer) {
      const toastHtml = `
        <div class="toast align-items-center text-white bg-success border-0" role="alert" aria-live="assertive" aria-atomic="true">
          <div class="d-flex">
            <div class="toast-body">
              ${bulkDeleteSuccessMessage}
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
    } else {
      console.error('Toast container #toast-container-fixed not found!');
    }
    sessionStorage.removeItem('bulkDeleteSuccessMessage'); // Clear the message after showing
  }
});
