document.addEventListener('DOMContentLoaded', function() {
    // Use event delegation for dynamically loaded comments
    document.body.addEventListener('click', function(event) {
        console.log("Clicked", event.target);
        let bookmarkButton = event.target.closest('.bookmark-button');
        if (!bookmarkButton && event.target.classList.contains('bookmark-button')) {
            bookmarkButton = event.target;
        }
        
        if (bookmarkButton) {
            console.log("Bookmark button clicked");
            const commentId = bookmarkButton.dataset.commentId;
            const url = `/comment/${commentId}/bookmark/`;
            const icon = bookmarkButton.querySelector('i');

            console.log("Fetching URL:", url);

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
            })
            .then(response => response.json())
            .then(data => {
                console.log("Response data:", data);
                if (data.bookmarked) {
                    icon.classList.remove('bi-bookmark');
                    icon.classList.add('bi-bookmark-fill', 'text-primary');
                } else {
                    icon.classList.remove('bi-bookmark-fill', 'text-primary');
                    icon.classList.add('bi-bookmark');
                }
            });
        }

        const pinButton = event.target.closest('.pin-comment-button');
        if (pinButton) {
            event.preventDefault();
            const commentId = pinButton.dataset.commentId;
            const isPinned = pinButton.dataset.isPinned === 'true';
            const url = `/comment/${commentId}/pin/`;
            const icon = pinButton.querySelector('i');

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    'is_pinned': !isPinned
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.is_pinned) {
                    icon.classList.remove('bi-pin');
                    icon.classList.add('bi-pin-fill', 'text-primary');
                    pinButton.dataset.isPinned = 'true';
                } else {
                    icon.classList.remove('bi-pin-fill', 'text-primary');
                    icon.classList.add('bi-pin');
                    pinButton.dataset.isPinned = 'false';
                }
            });
        }

        const likeButton = event.target.closest('.like-button');
        if (likeButton) {
            event.preventDefault();
            const commentId = likeButton.dataset.commentId;
            const url = `/comment/${commentId}/like/`;
            const icon = likeButton.querySelector('i');
            const likeCount = likeButton.querySelector('.like-count');

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.liked) {
                    icon.classList.remove('bi-hand-thumbs-up');
                    icon.classList.add('bi-hand-thumbs-up-fill', 'text-primary');
                } else {
                    icon.classList.remove('bi-hand-thumbs-up-fill', 'text-primary');
                    icon.classList.add('bi-hand-thumbs-up');
                }
                likeCount.textContent = data.likes_count;
            });
        }
    });

    // Function to get CSRF token
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Select All Checkbox functionality
    const selectAllCheckbox = document.getElementById('selectAll'); // Changed from select-all-tickets
    const commentCheckboxes = document.querySelectorAll('.form-check-input[type="checkbox"][value]'); // Select all checkboxes with a value
    const bulkActionGoButton = document.getElementById('bulk-action-go');
    const selectedCommentsCountSpan = document.getElementById('selected-comments-count');
    const bulkActionSelect = document.getElementById('bulk-action-select');
    const bulkActionForm = document.getElementById('bulk-action-form');

    // Get total comments count from data attribute in the HTML
    const totalCommentsCountFromHTML = parseInt(selectedCommentsCountSpan.dataset.totalComments || '0');
    console.log('dataset.totalComments:', selectedCommentsCountSpan.dataset.totalComments);
    console.log('totalCommentsCountFromHTML:', totalCommentsCountFromHTML);

    function updateSelectedCount() {
        const checkedCount = document.querySelectorAll('.form-check-input[type="checkbox"][value]:checked').length;
        selectedCommentsCountSpan.textContent = `${checkedCount} of ${totalCommentsCountFromHTML} selected`;
        bulkActionGoButton.disabled = checkedCount === 0;
    }

    function setGoButtonBehavior() {
        const selectedAction = bulkActionSelect.value;
        if (selectedAction === 'delete') {
            bulkActionForm.action = bulkActionForm.getAttribute('data-delete-url');
            bulkActionGoButton.removeAttribute('data-bs-toggle');
            bulkActionGoButton.removeAttribute('data-bs-target');
            bulkActionGoButton.type = 'button'; // Change to button for delete as well
        } else if (selectedAction === 'make_visible') {
            bulkActionForm.action = "{% url 'adminportal:bulk_make_comments_visible' %}"; // Assuming this URL exists
            bulkActionGoButton.removeAttribute('data-bs-toggle');
            bulkActionGoButton.removeAttribute('data-bs-target');
            bulkActionGoButton.type = 'submit';
        } else if (selectedAction === 'make_hidden') {
            bulkActionForm.action = "{% url 'adminportal:bulk_make_comments_hidden' %}"; // Assuming this URL exists
            bulkActionGoButton.removeAttribute('data-bs-toggle');
            bulkActionGoButton.removeAttribute('data-bs-target');
            bulkActionGoButton.type = 'submit';
        } else if (selectedAction === 'pin_comments') {
            bulkActionForm.action = "{% url 'adminportal:bulk_pin_comments' %}"; // Assuming this URL exists
            bulkActionGoButton.removeAttribute('data-bs-toggle');
            bulkActionGoButton.removeAttribute('data-bs-target');
            bulkActionGoButton.type = 'submit';
        } else if (selectedAction === 'unpin_comments') {
            bulkActionForm.action = "{% url 'adminportal:bulk_unpin_comments' %}"; // Assuming this URL exists
            bulkActionGoButton.removeAttribute('data-bs-toggle');
            bulkActionGoButton.removeAttribute('data-bs-target');
            bulkActionGoButton.type = 'submit';
        }
    }

    if (selectAllCheckbox) {
        selectAllCheckbox.addEventListener('change', function() {
            commentCheckboxes.forEach(checkbox => {
                checkbox.checked = this.checked;
            });
            updateSelectedCount();
        });
    }

    commentCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            if (!this.checked) {
                selectAllCheckbox.checked = false;
            } else {
                const allChecked = Array.from(commentCheckboxes).every(cb => cb.checked);
                selectAllCheckbox.checked = allChecked;
            }
            updateSelectedCount();
        });
    });

    if (bulkActionSelect) {
        bulkActionSelect.addEventListener('change', setGoButtonBehavior);
    }

    if (bulkActionGoButton) {
        bulkActionGoButton.addEventListener('click', function(event) {
            const selectedAction = bulkActionSelect.value;
            const selectedCommentIds = Array.from(document.querySelectorAll('.form-check-input[type="checkbox"][value]:checked')).map(cb => cb.value);

            if (selectedCommentIds.length === 0) {
                event.preventDefault();
                showToast('Please select at least one comment to perform this action.', 'danger');
                return;
            }

            // For delete action, show confirmation modal
            if (selectedAction === 'delete') {
                event.preventDefault();
                document.getElementById('bulkDeleteCommentIds').value = JSON.stringify(selectedCommentIds);
                document.getElementById('delete-count').textContent = selectedCommentIds.length;
                const deleteModal = new bootstrap.Modal(document.getElementById('deleteConfirmationModal'));
                deleteModal.show();
            } else {
                // For other actions, submit the form directly
                bulkActionForm.submit();
            }
        });
    }

    // Handle confirmation for deleting comments (assuming a modal with id 'deleteConfirmationModal' exists)
    const confirmDeleteCommentsBtn = document.getElementById('confirm-delete-comments'); // Changed from confirm-delete-tickets
    if (confirmDeleteCommentsBtn) {
        confirmDeleteCommentsBtn.addEventListener('click', function() {
            const selectedCommentIds = JSON.parse(document.getElementById('bulkDeleteCommentIds').value); // Changed from bulkDeleteTicketIds
            const deleteUrl = bulkActionForm.getAttribute('data-delete-url');
            const deleteModal = bootstrap.Modal.getInstance(document.getElementById('deleteConfirmationModal'));

            fetch(deleteUrl, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ comment_ids: selectedCommentIds }) // Changed from ticket_ids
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
                    if (deleteModal) {
                        deleteModal.hide();
                    }
                    sessionStorage.setItem('bulkDeleteSuccessMessage', data.message);
                    location.reload();
                } else {
                    if (deleteModal) {
                        deleteModal.hide();
                    }
                    showToast(data.message || 'An error occurred during deletion.', 'danger');
                    console.error('Bulk delete failed:', data.message);
                }
            })
            .catch(error => {
                if (deleteModal) {
                    deleteModal.hide();
                }
                showToast(error.message || 'An unexpected error occurred. Please try again.', 'danger');
                console.error('Error during bulk delete fetch:', error);
            });
        });
    }

    // Handle entries per page change
    const entriesPerPageSelect = document.getElementById('comments-per-page-select'); // Changed from entries-per-page
    if (entriesPerPageSelect) {
        entriesPerPageSelect.addEventListener('change', function() {
            const selectedValue = this.value;
            const currentUrl = new URL(window.location.href);
            currentUrl.searchParams.set('per_page', selectedValue);
            currentUrl.searchParams.set('page', 1);
            window.location.href = currentUrl.toString();
        });
    }

    // Function to show toast messages
    function showToast(message, type) {
        const toastContainer = document.getElementById('toast-container-fixed');
        if (toastContainer) {
            const toastHtml = `
                <div class="toast align-items-center text-white bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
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
        } else {
            console.error('Toast container #toast-container-fixed not found!');
        }
    }

    // Check for bulk delete success message in sessionStorage after page load
    const bulkDeleteSuccessMessage = sessionStorage.getItem('bulkDeleteSuccessMessage');
    if (bulkDeleteSuccessMessage) {
        showToast(bulkDeleteSuccessMessage, 'success');
        sessionStorage.removeItem('bulkDeleteSuccessMessage');
    }

    // Initial setup on page load
    setGoButtonBehavior();
    updateSelectedCount();
    if (bulkActionSelect) {
        bulkActionSelect.dispatchEvent(new Event('change'));
    }

    // Comment Search Suggestions (existing functionality)
    const commentSearchInput = document.getElementById('comment-search-input');
    const commentSuggestionsDiv = document.getElementById('comment-suggestions');

    if (commentSearchInput && commentSuggestionsDiv) {
        commentSearchInput.addEventListener('input', debounce(function() {
            const query = this.value.trim();
            commentSuggestionsDiv.style.width = commentSearchInput.offsetWidth + 'px'; // Dynamically set width
            if (query.length > 2) { // Only search if query is at least 3 characters
                fetch(`/admin/comments/search_suggestions/?q=${encodeURIComponent(query)}`)
                    .then(response => response.json())
                    .then(data => {
                        displaySearchSuggestions(data.suggestions, commentSuggestionsDiv, commentSearchInput);
                    })
                    .catch(error => console.error('Error fetching search suggestions:', error));
            } else {
                commentSuggestionsDiv.innerHTML = '';
                commentSuggestionsDiv.style.display = 'none';
            }
        }, 300)); // Debounce for 300ms

        document.addEventListener('click', function(event) {
            if (!commentSearchInput.contains(event.target) && !commentSuggestionsDiv.contains(event.target)) {
                commentSuggestionsDiv.innerHTML = '';
                commentSuggestionsDiv.style.display = 'none';
            }
        });
    }

    function displaySearchSuggestions(suggestions, container, inputElement) {
        container.innerHTML = '';
        if (suggestions.length > 0) {
            suggestions.forEach(suggestion => {
                const item = document.createElement('div');
                item.classList.add('autocomplete-item');
                item.textContent = suggestion;
                item.addEventListener('click', function() {
                    inputElement.value = suggestion;
                    container.innerHTML = '';
                    container.style.display = 'none';
                    inputElement.closest('form').submit();
                });
                container.appendChild(item);
            });
            container.style.display = 'block';
        } else {
            container.style.display = 'none';
        }
    }

    // Mention functionality
    const addCommentTextarea = document.getElementById('addCommentTextarea');
    const mentionResultsDiv = document.querySelector('.mention-results');

    if (addCommentTextarea && mentionResultsDiv) {
        addCommentTextarea.addEventListener('input', debounce(function() {
            const text = this.value;
            const cursorPosition = this.selectionStart;
            const textBeforeCursor = text.substring(0, cursorPosition);
            const mentionMatch = textBeforeCursor.match(/@(\w*)$/); // Matches @ followed by zero or more word characters at the end of the string before the cursor

            if (mentionMatch) {
                const query = mentionMatch[1];
                // Only fetch if there's a query or if the user just typed '@'
                if (query.length >= 0) { // Allow empty query to show all users or initial suggestions
                    fetch(`/admin/get-users-json/?q=${encodeURIComponent(query)}`)
                        .then(response => response.json())
                        .then(data => {
                            displayMentionSuggestions(data.users, mentionResultsDiv, addCommentTextarea, cursorPosition, mentionMatch[0].length);
                        })
                        .catch(error => console.error('Error fetching user suggestions:', error));
                } else {
                    mentionResultsDiv.innerHTML = '';
                    mentionResultsDiv.style.display = 'none';
                }
            } else {
                mentionResultsDiv.innerHTML = '';
                mentionResultsDiv.style.display = 'none';
            }
        }, 300));

        document.addEventListener('click', function(event) {
            if (!addCommentTextarea.contains(event.target) && !mentionResultsDiv.contains(event.target)) {
                mentionResultsDiv.innerHTML = '';
                mentionResultsDiv.style.display = 'none';
            }
        });
    }

    function displayMentionSuggestions(users, container, textarea, cursorPosition, matchLength) {
        container.innerHTML = '';
        if (users.length > 0) {
            users.forEach(user => {
                const item = document.createElement('div');
                item.classList.add('list-group-item', 'list-group-item-action');
                item.textContent = user.username;
                item.addEventListener('click', function() {
                    const currentText = textarea.value;
                    const textBeforeMatch = currentText.substring(0, cursorPosition - matchLength);
                    const textAfterMatch = currentText.substring(cursorPosition);
                    const newText = `${textBeforeMatch}@${user.username} ${textAfterMatch}`;
                    textarea.value = newText;
                    container.innerHTML = '';
                    container.style.display = 'none';
                    textarea.focus();
                    // Set cursor position after the inserted username and a space
                    textarea.selectionStart = textarea.selectionEnd = textBeforeMatch.length + user.username.length + 2;
                });
                container.appendChild(item);
            });
            container.style.display = 'block';
            // Position the suggestions div directly below the textarea
            const textareaRect = textarea.getBoundingClientRect();
            const containerRect = container.parentElement.getBoundingClientRect(); // Get parent's rect for relative positioning
            container.style.position = 'absolute';
            container.style.top = `${textareaRect.bottom - containerRect.top + window.scrollY}px`;
            container.style.left = `${textareaRect.left - containerRect.left + window.scrollX}px`;
            container.style.width = `${textareaRect.width}px`;
            container.style.zIndex = '1000'; // Ensure it's above other elements
        } else {
            container.style.display = 'none';
        }
    }

    // Debounce function to limit API calls
    function debounce(func, delay) {
        let timeout;
        return function(...args) {
            const context = this;
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(context, args), delay);
        };
    }
});
