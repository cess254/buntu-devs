document.addEventListener('DOMContentLoaded', () => {
  console.log('settings.js script loaded and DOMContentLoaded event fired.');
  // Custom tab activation logic for settings page
  const settingsNavLinks = document.querySelectorAll('#settingsList .list-group-item-action[data-section]');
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
      settingsList.style.display = 'flex'; // Ensure it's visible and uses flex for column layout
    }
  }

  settingsNavLinks.forEach(link => {
    link.addEventListener('click', function(event) {
      event.preventDefault(); // Prevent default link behavior
      const sectionId = this.getAttribute('data-section');
      activateSettingsSection(sectionId);
    });
  });

  // Initial tab activation based on URL hash or default to first tab
  const initialHash = window.location.hash.substring(1); // Remove '#'
  if (initialHash) {
    const targetTabLink = document.querySelector(`#settingsList a[data-section="${initialHash}"]`);
    if (targetTabLink) {
      activateSettingsSection(initialHash);
    } else {
      // If hash doesn't match any tab, default to system settings
      activateSettingsSection('system-settings');
    }
  } else {
    // Default to system settings if no hash
    activateSettingsSection('system-settings');
  }

  // New script for Ticket Configuration Profiles
  function showProfileForm(isEdit = false, profileData = {}) {
    console.log('settings.js: showProfileForm called. isEdit:', isEdit, 'profileData:', profileData);
    const profileForm = document.getElementById('profileForm');
    const showFormBtn = document.getElementById('showFormBtn');
    const formTitle = document.getElementById('formTitle');
    const profileIdInput = document.getElementById('profileIdInput');
    const ticketConfigForm = document.getElementById('ticketConfigForm');

    if (profileForm) {
        profileForm.classList.remove('d-none');
        profileForm.style.display = 'block'; // Ensure it's displayed
        console.log('settings.js: profileForm display updated.');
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
        // The 'is_active' checkbox is no longer part of the form, so remove this line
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
    // Ensure the form is reset and profileIdInput is empty on page load
    const ticketConfigForm = document.getElementById('ticketConfigForm');
    const profileIdInput = document.getElementById('profileIdInput');
    if (ticketConfigForm) {
        ticketConfigForm.reset();
    }
    if (profileIdInput) {
        profileIdInput.value = '';
    }
  }

  // Simplified event listeners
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

  // Delete Profile button functionality
  document.querySelectorAll('.delete-profile-btn').forEach(button => {
      button.addEventListener('click', function() {
          console.log('Delete profile button clicked. Profile ID:', this.dataset.profileId);
          const profileId = this.dataset.profileId;
          const profileUrl = this.dataset.profileUrl;
          const deleteProfileForm = document.getElementById('deleteProfileForm');
          
          if (deleteProfileForm) {
              deleteProfileForm.action = profileUrl;
              const deleteProfileModalElement = document.getElementById('deleteProfileModal');
              console.log('settings.js: deleteProfileModalElement found:', deleteProfileModalElement); // Debugging line
              if (deleteProfileModalElement) {
                  const deleteModal = new bootstrap.Modal(deleteProfileModalElement);
                  deleteModal.show();
              } else {
                  console.error('settings.js: deleteProfileModal element not found!');
              }
          }
      });
  });

  // Toggle switch functionality for Notifications & Emails
  document.querySelectorAll('.form-check-input').forEach(switchEl => {
    switchEl.addEventListener('change', function() {
      const statusBadge = this.closest('.form-switch').nextElementSibling;
      if (statusBadge) { // Ensure statusBadge exists before manipulating
        if (this.checked) {
          statusBadge.textContent = 'Enabled';
          statusBadge.className = 'status-badge badge-active';
          statusBadge.innerHTML = '<i class="fas fa-check-circle"></i> Enabled';
        } else {
          statusBadge.textContent = 'Disabled';
          statusBadge.className = 'status-badge badge-disabled';
          statusBadge.innerHTML = '<i class="fas fa-times-circle"></i> Disabled';
        }
      }
    });
  });


  // Generic Save button functionality for all settings forms, excluding specific ones
  document.querySelectorAll('.btn-save:not(#saveTicketProfileBtn)').forEach(saveBtn => {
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

  // Specific Save button functionality for Ticket Configuration Profile form
  const saveTicketProfileBtn = document.getElementById('saveTicketProfileBtn');
  const ticketConfigForm = document.getElementById('ticketConfigForm');

  if (ticketConfigForm) {
      ticketConfigForm.addEventListener('submit', function(event) {
          // Check if the submission was triggered by a "Set Active" button
          const submitter = event.submitter;
          const isSetActiveButton = submitter && submitter.classList.contains('btn-success') && submitter.textContent.includes('Set Active');

          // Prevent default submission unless explicitly triggered by saveTicketProfileBtn OR a "Set Active" button
          if (!this._isExplicitlySubmitted && !isSetActiveButton) {
              event.preventDefault();
              console.warn('Prevented unintended submission of ticketConfigForm.');
          }
          this._isExplicitlySubmitted = false; // Reset flag after potential submission
      });
  }

  if (saveTicketProfileBtn) {
      saveTicketProfileBtn.addEventListener('click', function(event) {
          event.preventDefault(); // Prevent default form submission for animation
          const form = this.closest('form');
          form._isExplicitlySubmitted = true; // Set flag to allow submission
          const originalText = this.innerHTML;
          this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving...';
          this.disabled = true;

          // Submit the form after a short delay to show animation
          setTimeout(() => {
              form.submit();
          }, 500); // Short delay before actual submission
      });
  }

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

  console.log('settings.js: smtpPasswordField', smtpPasswordField);
  console.log('settings.js: toggleSmtpPasswordVisibilityBtn', toggleSmtpPasswordVisibilityBtn);
  console.log('settings.js: eyeIcon', eyeIcon);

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

  // Enforce single selection for global_notification_method checkboxes
  const notificationCheckboxes = document.querySelectorAll('input[name="global_notification_method"][type="checkbox"]');

  notificationCheckboxes.forEach(checkbox => {
      checkbox.addEventListener('change', function() {
          if (this.checked) {
              notificationCheckboxes.forEach(otherCheckbox => {
                  if (otherCheckbox !== this) {
                      otherCheckbox.checked = false;
                  }
              });
          }
      });
  });

  // Script for dynamic breadcrumb update on profile_settings page
  const profileTabs = document.getElementById('profileTabs');
  const currentProfileTabSpan = document.getElementById('current-profile-tab');

  if (profileTabs && currentProfileTabSpan) {
    profileTabs.addEventListener('shown.bs.tab', function (event) {
      const activeTabName = event.target.textContent; // Get the text of the activated tab
      currentProfileTabSpan.textContent = activeTabName;
    });
  }

  // Sidebar behavior for settings page
  const offcanvasSidebar = document.getElementById('offcanvasSidebar');
  const settingsSidebar = document.getElementById('settingsSidebar');
  const body = document.body;

  if (offcanvasSidebar && settingsSidebar && body.classList.contains('settings-page-active')) {
    const offcanvas = new bootstrap.Offcanvas(offcanvasSidebar);

    // When the offcanvas sidebar is shown
    offcanvasSidebar.addEventListener('show.bs.offcanvas', function () {
      if (body.classList.contains('settings-page-active')) {
        settingsSidebar.style.display = 'none'; // Hide the settings sidebar
      }
    });

    // When the offcanvas sidebar is hidden
    offcanvasSidebar.addEventListener('hidden.bs.offcanvas', function () {
      if (body.classList.contains('settings-page-active')) {
        settingsSidebar.style.display = 'flex'; // Show the settings sidebar again
        // Let Bootstrap handle the complete removal/reset of the offcanvas state
      }
    });

    // Override the default close button behavior for the offcanvas on settings page
    const offcanvasCloseButton = offcanvasSidebar.querySelector('.btn-close');
    if (offcanvasCloseButton) {
      offcanvasCloseButton.addEventListener('click', function(event) {
        if (body.classList.contains('settings-page-active')) {
          event.preventDefault(); // Prevent default Bootstrap close behavior
          offcanvas.hide(); // Manually trigger hide to use our custom hidden.bs.offcanvas logic
        }
        // If not on settings page, default Bootstrap behavior applies (collapse)
      });
    }
  }
});
