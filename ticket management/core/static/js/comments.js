document.addEventListener('DOMContentLoaded', function() {
    console.log('comments.js: DOMContentLoaded fired.'); // Debug: Check if script runs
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

    // Debounce function to limit API calls
    function debounce(func, delay) {
        let timeout;
        return function(...args) {
            const context = this;
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(context, args), delay);
        };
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

    // Get settings from the comment div in comment_item.html
    // This needs to be done dynamically as comment_item.html is included multiple times
    function getCommentActionSettings(targetElement) {
        const commentDiv = targetElement.closest('.comment');
        if (commentDiv) {
            return {
                enableCommentsPin: commentDiv.dataset.enableCommentsPin === 'true', // Correctly read plural
                enableCommentBookmarks: commentDiv.dataset.enableCommentBookmarks === 'true',
                enableCommentLikes: commentDiv.dataset.enableCommentLikes === 'true'
            };
        }
        return { enableCommentsPin: false, enableCommentBookmarks: false, enableCommentLikes: false }; // Correctly return plural
    }

    // Use event delegation for dynamically loaded comments
    document.body.addEventListener('click', function(event) {
        const settings = getCommentActionSettings(event.target);

        let bookmarkButton = event.target.closest('.bookmark-button');
        if (bookmarkButton && settings.enableCommentBookmarks) {
            const commentId = bookmarkButton.dataset.commentId;
            const url = `/comment/${commentId}/bookmark/`;
            const icon = bookmarkButton.querySelector('i');

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
            })
            .then(response => response.json())
            .then(data => {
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
        if (pinButton && settings.enableCommentsPin) {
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
            .then(response => {
                if (!response.ok) {
                    return response.text().then(text => { throw new Error(text); });
                }
                return response.json();
            })
            .then(data => {
                if (data.is_pinned) {
                    icon.classList.remove('bi-pin');
                    icon.classList.add('bi-pin-fill', 'text-primary');
                    pinButton.dataset.isPinned = 'true';
                    showToast('Comment pinned successfully!', 'success');
                } else {
                    icon.classList.remove('bi-pin-fill', 'text-primary');
                    icon.classList.add('bi-pin');
                    pinButton.dataset.isPinned = 'false';
                    showToast('Comment unpinned successfully!', 'success');
                }
                // Update the comments list with the new HTML
                const commentsListContainer = document.querySelector('.comments-list');
                if (commentsListContainer && data.updated_comment_items_html) {
                    commentsListContainer.innerHTML = ''; // Clear existing comments
                    data.updated_comment_items_html.forEach(commentHtml => {
                        const tempDiv = document.createElement('div');
                        tempDiv.innerHTML = commentHtml;
                        commentsListContainer.appendChild(tempDiv.firstElementChild);
                    });
                }
            })
            .catch(error => {
                console.error('Error pinning/unpinning comment:', error);
                showToast('An error occurred while pinning/unpinning comment. Please try again.', 'danger');
            });
        }

        const likeButton = event.target.closest('.like-button');
        if (likeButton && settings.enableCommentLikes) {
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

        const deleteButton = event.target.closest('.delete-comment-button');
        if (deleteButton) {
            event.preventDefault();
            const commentId = deleteButton.dataset.commentId;
            
            // Show confirmation modal for individual delete
            document.getElementById('singleDeleteCommentId').value = commentId;
            const singleDeleteModal = new bootstrap.Modal(document.getElementById('singleDeleteConfirmationModal'));
            singleDeleteModal.show();
        }
    });

    // Handle confirmation for deleting a single comment
    const confirmSingleDeleteCommentBtn = document.getElementById('confirm-single-delete-comment');
    if (confirmSingleDeleteCommentBtn) {
        confirmSingleDeleteCommentBtn.addEventListener('click', function() {
            const commentId = document.getElementById('singleDeleteCommentId').value;
            const deleteUrl = `/admin/comments/${commentId}/delete/`; // Assuming this URL exists
            const singleDeleteModal = bootstrap.Modal.getInstance(document.getElementById('singleDeleteConfirmationModal'));

            fetch(deleteUrl, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest' // Add this header
                },
                body: JSON.stringify({ comment_id: commentId })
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
                    if (singleDeleteModal) {
                        singleDeleteModal.hide();
                    }
                    sessionStorage.setItem('singleDeleteSuccessMessage', data.message);
                    location.reload();
                } else {
                    if (singleDeleteModal) {
                        singleDeleteModal.hide();
                    }
                    showToast(data.message || 'An error occurred during deletion.', 'danger');
                    console.error('Single delete failed:', data.message);
                }
            })
            .catch(error => {
                if (singleDeleteModal) {
                    singleDeleteModal.hide();
                }
                showToast(error.message || 'An unexpected error occurred. Please try again.', 'danger');
                console.error('Error during single delete fetch:', error);
            });
        });
    }

    // Reply button functionality
    document.body.addEventListener('click', function(event) {
        const replyButton = event.target.closest('.reply-button');
        if (replyButton) {
            event.preventDefault();
            const commentId = replyButton.dataset.commentId;
            const replyForm = document.querySelector(`.reply-form[data-comment-id="${commentId}"]`);
            if (replyForm) {
                replyForm.style.display = replyForm.style.display === 'none' ? 'block' : 'none';
                if (replyForm.style.display === 'block') {
                    replyForm.querySelector('.reply-textarea').focus();
                }
            }
        }

        const cancelReplyButton = event.target.closest('.cancel-reply-button');
        if (cancelReplyButton) {
            event.preventDefault();
            const replyForm = cancelReplyButton.closest('.reply-form');
            if (replyForm) {
                replyForm.style.display = 'none';
                replyForm.querySelector('.reply-textarea').value = ''; // Clear textarea on cancel
            }
        }

        const postReplyButton = event.target.closest('.post-reply-button');
        if (postReplyButton) {
            event.preventDefault();
            const replyForm = postReplyButton.closest('.reply-form');
            const replyTextarea = replyForm.querySelector('.reply-textarea');
            const replyContent = replyTextarea.value.trim();
            const parentCommentId = replyForm.dataset.commentId;
            const ticketId = document.getElementById('addCommentTextarea').dataset.ticketId; // Get ticket ID from main comment textarea

            if (!replyContent) {
                showToast('Reply content cannot be empty.', 'danger');
                return;
            }

            fetch('/admin/tickets/add-comment/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest' // Add this header
                },
                body: JSON.stringify({
                    ticket_id: ticketId,
                    content: replyContent,
                    parent_comment_id: parentCommentId,
                    is_public: true // Replies are typically public
                })
            })

            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    showToast('Reply posted successfully!', 'success');
                    replyTextarea.value = ''; // Clear the textarea
                    replyForm.style.display = 'none'; // Hide the form
                    
                    // Re-fetch and update comments after a reply
                    const commentsListContainer = document.querySelector('.comments-list');
                    const ticketId = document.getElementById('addCommentTextarea').dataset.ticketId;
                    fetch(`/comment/${data.comment_id}/get_all_for_ticket/?ticket_id=${ticketId}`) // Assuming a new endpoint to get all comments
                        .then(response => response.json())
                        .then(commentData => {
                            if (commentsListContainer && commentData.updated_comment_items_html) {
                                commentsListContainer.innerHTML = ''; // Clear existing comments
                                commentData.updated_comment_items_html.forEach(commentHtml => {
                                    const tempDiv = document.createElement('div');
                                    tempDiv.innerHTML = commentHtml;
                                    commentsListContainer.appendChild(tempDiv.firstElementChild);
                                });
                            }
                        })
                        .catch(error => console.error('Error fetching comments after reply:', error));

                } else {
                    showToast(data.message || 'Failed to post reply.', 'danger');
                }
            })
            .catch(error => {
                console.error('Error posting reply:', error);
                showToast('An error occurred while posting reply. Please try again.', 'danger');
            });
        }
    });

    // Select All Checkbox functionality (Conditional execution)
    const selectedCommentsCountSpan = document.getElementById('selected-comments-count');
    const bulkActionGoButton = document.getElementById('bulk-action-go');
    const bulkActionSelect = document.getElementById('bulk-action-select');
    const bulkActionForm = document.getElementById('bulk-action-form');

    if (selectedCommentsCountSpan && bulkActionGoButton && bulkActionSelect && bulkActionForm) {
        // Use event delegation for select-all-checkbox and comment-checkboxes
        document.addEventListener('change', function(event) {
            if (event.target.classList.contains('select-all-checkbox')) {
                const isChecked = event.target.checked;
                document.querySelectorAll('.comment-checkbox').forEach(checkbox => {
                    checkbox.checked = isChecked;
                });
                updateSelectedCount();
            } else if (event.target.classList.contains('comment-checkbox')) {
                const selectAllCheckbox = document.querySelector('.select-all-checkbox');
                if (selectAllCheckbox) {
                    if (!event.target.checked) {
                        selectAllCheckbox.checked = false;
                    } else {
                        const allChecked = Array.from(document.querySelectorAll('.comment-checkbox')).every(cb => cb.checked);
                        selectAllCheckbox.checked = allChecked;
                    }
                }
                updateSelectedCount();
            }
        });
        
        // Get total comments count from data attribute in the HTML
        const totalCommentsCountFromHTML = parseInt(selectedCommentsCountSpan.dataset.totalComments || '0');

        function updateSelectedCount() {
            const checkedCount = document.querySelectorAll('.comment-checkbox:checked').length;
            selectedCommentsCountSpan.textContent = `${checkedCount} of ${totalCommentsCountFromHTML} selected`;
            bulkActionGoButton.disabled = checkedCount === 0;
        }

        function setBulkActionFormAction() {
            const selectedAction = bulkActionSelect.value;
            if (selectedAction === 'delete') {
                bulkActionForm.action = bulkActionForm.getAttribute('data-delete-url');
            } else if (selectedAction === 'pin') {
                bulkActionForm.action = bulkActionForm.getAttribute('data-pin-url');
            } else if (selectedAction === 'unpin') {
                bulkActionForm.action = bulkActionForm.getAttribute('data-unpin-url');
            }
            // For all bulk actions, we'll use a fetch request, so the form's default submit behavior is prevented.
            // The 'action' attribute is primarily for clarity and fallback, but not directly used for fetch.
        }

        if (bulkActionSelect) {
            bulkActionSelect.addEventListener('change', setBulkActionFormAction);
        }

        if (bulkActionGoButton) {
            bulkActionGoButton.addEventListener('click', function(event) {
                event.preventDefault(); // Prevent default form submission

                const selectedAction = bulkActionSelect.value;
                const selectedCommentIds = Array.from(document.querySelectorAll('.comment-checkbox:checked')).map(cb => cb.value);

                if (selectedCommentIds.length === 0) {
                    showToast('Please select at least one comment to perform this action.', 'danger');
                    return;
                }

                let url = '';
                let successMessage = '';
                let errorMessage = '';

                if (selectedAction === 'delete') {
                    url = bulkActionForm.getAttribute('data-delete-url');
                    successMessage = 'Selected comments deleted successfully!';
                    errorMessage = 'Failed to delete selected comments.';
                    
                    // Show confirmation modal for bulk delete
                    document.getElementById('bulkCommentIds').value = JSON.stringify(selectedCommentIds);
                    document.getElementById('delete-count').textContent = selectedCommentIds.length;
                    const deleteModal = new bootstrap.Modal(document.getElementById('deleteConfirmationModal'));
                    deleteModal.show();
                    return; // Exit to wait for modal confirmation
                } else if (selectedAction === 'pin') {
                    url = bulkActionForm.getAttribute('data-pin-url');
                    successMessage = 'Selected comments pinned successfully!';
                    errorMessage = 'Failed to pin selected comments.';
                } else if (selectedAction === 'unpin') {
                    url = bulkActionForm.getAttribute('data-unpin-url');
                    successMessage = 'Selected comments unpinned successfully!';
                    errorMessage = 'Failed to unpin selected comments.';
                } else {
                    showToast('Please select a valid bulk action.', 'danger');
                    return;
                }

                // Perform fetch request for pin/unpin actions
                fetch(url, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': getCookie('csrftoken'),
                        'Content-Type': 'application/json',
                        'X-Requested-With': 'XMLHttpRequest'
                    },
                    body: JSON.stringify({ comment_ids: selectedCommentIds })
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
                        showToast(successMessage, 'success');
                        location.reload(); // Reload page to reflect changes
                    } else {
                        showToast(data.message || errorMessage, 'danger');
                        console.error('Bulk action failed:', data.message);
                    }
                })
                .catch(error => {
                    showToast(error.message || 'An unexpected error occurred. Please try again.', 'danger');
                    console.error('Error during bulk action fetch:', error);
                });
            });
        }

        // Handle confirmation for deleting comments (assuming a modal with id 'deleteConfirmationModal' exists)
        const confirmDeleteCommentsBtn = document.getElementById('confirm-delete-comments');
        if (confirmDeleteCommentsBtn) {
            confirmDeleteCommentsBtn.addEventListener('click', function() {
                const selectedCommentIds = JSON.parse(document.getElementById('bulkCommentIds').value);
                const deleteUrl = bulkActionForm.getAttribute('data-delete-url');
                const deleteModal = bootstrap.Modal.getInstance(document.getElementById('deleteConfirmationModal'));

                fetch(deleteUrl, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': getCookie('csrftoken'),
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ comment_ids: selectedCommentIds })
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
                        sessionStorage.setItem('bulkActionSuccessMessage', data.message);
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
        const entriesPerPageSelect = document.getElementById('comments-per-page-select');
        if (entriesPerPageSelect) {
            entriesPerPageSelect.addEventListener('change', function() {
                const selectedValue = this.value;
                const currentUrl = new URL(window.location.href);
                currentUrl.searchParams.set('per_page', selectedValue);
                currentUrl.searchParams.set('page', 1);
                window.location.href = currentUrl.toString();
            });
        }

        // Check for bulk action success message in sessionStorage after page load
        const bulkActionSuccessMessage = sessionStorage.getItem('bulkActionSuccessMessage');
        if (bulkActionSuccessMessage) {
            showToast(bulkActionSuccessMessage, 'success');
            sessionStorage.removeItem('bulkActionSuccessMessage');
        }

        // Check for single delete success message in sessionStorage after page load
        const singleDeleteSuccessMessage = sessionStorage.getItem('singleDeleteSuccessMessage');
        if (singleDeleteSuccessMessage) {
            showToast(singleDeleteSuccessMessage, 'success');
            sessionStorage.removeItem('singleDeleteSuccessMessage');
        }

        // Initial setup on page load
        setBulkActionFormAction();
        updateSelectedCount();
        if (bulkActionSelect) {
            bulkActionSelect.dispatchEvent(new Event('change'));
        }
    }

    // Comment Search Suggestions (existing functionality)
    const commentSearchInput = document.getElementById('comment-search-input');
    const commentSuggestionsDiv = document.getElementById('comment-suggestions');

    if (commentSearchInput && commentSuggestionsDiv) {
        commentSearchInput.addEventListener('input', debounce(function() {
            const query = this.value.trim();
            commentSuggestionsDiv.style.width = commentSearchInput.offsetWidth + 'px'; // Dynamically set width
            if (query.length > 0) { // Search as soon as user types one character
                const suggestionsUrl = commentSearchInput.dataset.suggestionsUrl;
                if (suggestionsUrl) {
                    fetch(`${suggestionsUrl}?q=${encodeURIComponent(query)}`)
                        .then(response => response.json())
                        .then(data => {
                            displaySearchSuggestions(data.suggestions, commentSuggestionsDiv, commentSearchInput);
                        })
                        .catch(error => console.error('Error fetching search suggestions:', error));
                } else {
                    console.error('Search suggestions URL not found on comment-search-input.');
                }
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
        const textareaParent = addCommentTextarea.parentNode;
        const addCommentButton = document.querySelector('.add-comment-button');

        // Get settings from data attributes
        const enableComments = addCommentTextarea.dataset.enableComments === 'true';
        const mentionClients = addCommentTextarea.dataset.mentionClients === 'true';
        const mentionEmployees = addCommentTextarea.dataset.mentionEmployees === 'true';
        const mentionAdmins = addCommentTextarea.dataset.mentionAdmins === 'true';
        const currentUserRole = addCommentTextarea.dataset.currentUserRole;

        // Determine if the current user's role is allowed to mention based on settings
        let canCurrentUserMention = false;
        if (currentUserRole === 'admin' && mentionAdmins) {
            canCurrentUserMention = true;
        } else if (currentUserRole === 'employee' && mentionEmployees) {
            canCurrentUserMention = true;
        } else if (currentUserRole === 'client' && mentionClients) {
            canCurrentUserMention = true;
        }

        // Disable comment textarea and button if comments are not enabled
        if (!enableComments) {
            addCommentTextarea.disabled = true;
            addCommentTextarea.placeholder = "Comments are currently disabled.";
            if (addCommentButton) {
                addCommentButton.disabled = true;
            }
            mentionResultsDiv.innerHTML = '';
            mentionResultsDiv.style.display = 'none';
            return; // Exit if comments are disabled
        }

        // If current user's role is not allowed to mention, disable mention functionality
        if (!canCurrentUserMention) {
            addCommentTextarea.placeholder = "Add a comment (mentions are disabled for your role).";
            // Prevent mention suggestions from appearing
            addCommentTextarea.removeEventListener('input', debounce); // Remove existing listener if any
            mentionResultsDiv.innerHTML = '';
            mentionResultsDiv.style.display = 'none';
            // No return here, as the user can still add comments, just not mentions.
        } else {
            // Ensure the parent of the textarea is relatively positioned for absolute positioning of suggestions
            if (textareaParent && getComputedStyle(textareaParent).position === 'static') {
                textareaParent.style.position = 'relative';
            }

            // Move mentionResultsDiv to be a child of the textarea's parent if it's not already
            // This is crucial for it to scroll with the textarea's containing block
            if (mentionResultsDiv.parentNode !== textareaParent) {
                textareaParent.appendChild(mentionResultsDiv);
            }

            addCommentTextarea.addEventListener('input', debounce(function() {
                const text = this.value;
                const cursorPosition = this.selectionStart;
                const textBeforeCursor = text.substring(0, cursorPosition);
                // Updated regex to match @ followed by zero or more word characters, preceded by space or start of line
                const mentionMatch = textBeforeCursor.match(/(?:^|\s)@(\w*)$/); 

                if (mentionMatch) { // Only check for match, canCurrentUserMention handles overall ability
                    const query = mentionMatch[1];
                    const currentTicketId = addCommentTextarea.dataset.ticketId; // Get ticket ID from data attribute

                    let fetchUrl = `/admin/get-mentionable-users-json/?q=${encodeURIComponent(query)}`;
                    if (currentTicketId) {
                        fetchUrl += `&ticket_id=${encodeURIComponent(currentTicketId)}`;
                    }

                    // Only fetch if there's a query or if we want to show all users on initial @
                    if (query.length >= 0) { 
                        fetch(fetchUrl)
                            .then(response => {
                                console.log('Fetch response status:', response.status, 'ok:', response.ok);
                                if (!response.ok) {
                                    console.error(`HTTP error! status: ${response.status}`);
                                    return response.text().then(text => { throw new Error(text); });
                                }
                                return response.json();
                            })
                            .then(data => {
                                console.log('Received user data:', data); // Log the received data
                                displayMentionSuggestions(data, mentionResultsDiv, addCommentTextarea, cursorPosition, mentionMatch[0].length);
                            })
                            .catch(error => console.error('Error fetching user suggestions:', error));
                    } else {
                        mentionResultsDiv.innerHTML = '';
                        mentionResultsDiv.style.display = 'none';
                    }
                } else {
                    // If no mention match, hide suggestions
                    mentionResultsDiv.innerHTML = '';
                    mentionResultsDiv.style.display = 'none';
                }
            }, 300));
        }

        document.addEventListener('click', function(event) {
            if (!addCommentTextarea.contains(event.target) && !mentionResultsDiv.contains(event.target)) {
                mentionResultsDiv.innerHTML = '';
                mentionResultsDiv.style.display = 'none';
            }
        });
    }

    function displayMentionSuggestions(users, container, textarea, cursorPosition, matchLength) {
        container.innerHTML = '';
        // Defensive check: ensure users is an array
        if (!Array.isArray(users)) {
            console.error('displayMentionSuggestions received non-array data:', users);
            container.style.display = 'none';
            return;
        }

        if (users.length > 0) {
            users.forEach(user => {
                const item = document.createElement('div');
                item.classList.add('list-group-item', 'list-group-item-action', 'd-flex', 'align-items-center');
                item.style.cursor = 'pointer';
                item.style.padding = '8px 12px'; // Adjust padding for better spacing
                item.style.border = 'none'; // Remove default list-group-item border
                item.style.borderBottom = '1px solid #eee'; // Add subtle separator

                const avatar = document.createElement('div');
                avatar.classList.add('rounded-circle', 'd-flex', 'justify-content-center', 'align-items-center', 'me-2');
                avatar.style.width = '36px'; // Slightly larger avatar
                avatar.style.height = '36px';
                avatar.style.backgroundColor = '#0d6efd'; // Bootstrap primary blue
                avatar.style.color = 'white';
                avatar.style.fontWeight = 'bold';
                avatar.style.fontSize = '16px';
                avatar.textContent = (user.username).charAt(0).toUpperCase(); // First letter of username

                const userInfo = document.createElement('div');
                const usernameDisplay = document.createElement('div');
                usernameDisplay.classList.add('fw-bold');
                usernameDisplay.textContent = user.username; // Display username

                const roleDisplay = document.createElement('div');
                roleDisplay.classList.add('text-muted');
                roleDisplay.style.fontSize = '0.85em';
                roleDisplay.textContent = `(${user.role.charAt(0).toUpperCase() + user.role.slice(1)})`; // Display role

                userInfo.appendChild(usernameDisplay);
                userInfo.appendChild(roleDisplay);
                item.appendChild(avatar);
                item.appendChild(userInfo);

                item.addEventListener('click', function() {
                    const currentText = textarea.value;
                    const mentionStartIndex = cursorPosition - matchLength;
                    const textBeforeMention = currentText.substring(0, mentionStartIndex);
                    const textAfterMention = currentText.substring(cursorPosition);
                    
                    // Format: @[user_id:username]
                    const mentionTag = `@[${user.id}:${user.username}]`;
                    const newText = `${textBeforeMention}${mentionTag} ${textAfterMention}`;
                    textarea.value = newText;
                    container.innerHTML = '';
                    container.style.display = 'none';
                    textarea.focus();
                    textarea.selectionStart = textarea.selectionEnd = textBeforeMention.length + mentionTag.length + 1;
                });
                container.appendChild(item);
            });
            // Remove bottom border from the last item
            if (container.lastChild) {
                container.lastChild.style.borderBottom = 'none';
            }

            container.style.display = 'block';
            container.style.borderRadius = '0.5rem'; // Rounded corners for the container
            container.style.boxShadow = '0 0.125rem 0.25rem rgba(0, 0, 0, 0.075)'; // Subtle shadow
            container.style.backgroundColor = 'white'; // Ensure background is white
            container.style.overflow = 'hidden'; // Clip content to rounded corners

            // Position relative to the textarea's parent
            container.style.position = 'absolute';
            container.style.top = `${textarea.offsetTop + textarea.offsetHeight}px`; // Position below the textarea, relative to its parent
            container.style.left = `${textarea.offsetLeft}px`; // Align with the left edge of the textarea, relative to its parent
            container.style.width = `${textarea.offsetWidth}px`; // Match textarea width
            container.style.zIndex = '1000';
        } else {
            container.style.display = 'none';
        }
    }

    // Add Comment functionality
    const addCommentButton = document.querySelector('.add-comment-button');
    if (addCommentButton) {
        console.log('comments.js: Add Comment button found.'); // Debug: Check if button is found
        addCommentButton.addEventListener('click', function(event) {
            console.log('comments.js: Add Comment button clicked.'); // Debug: Check if click event fires
            event.preventDefault(); // Prevent default form submission

            const addCommentTextarea = document.getElementById('addCommentTextarea');
            const commentContent = addCommentTextarea.value.trim();
            const ticketId = addCommentTextarea.dataset.ticketId;
            let isPublic = true; // Default to true

            const commentVisibilityToggle = document.getElementById('commentVisibilityToggle');
            if (commentVisibilityToggle) {
                isPublic = commentVisibilityToggle.checked;
            } else {
                console.warn('comments.js: commentVisibilityToggle element not found. Defaulting is_public to true.');
            }

            if (!commentContent) {
                showToast('Comment content cannot be empty.', 'danger');
                return;
            }

            if (!ticketId) {
                showToast('Ticket ID is missing. Cannot add comment.', 'danger');
                console.error('comments.js: Ticket ID is missing from addCommentTextarea.dataset.ticketId');
                return;
            }

            fetch('/admin/tickets/add-comment/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json',
                    'X-Requested-With': 'XMLHttpRequest' // Add this header
                },
                body: JSON.stringify({
                    ticket_id: ticketId,
                    content: commentContent,
                    is_public: isPublic
                })
            })
            .then(response => {
                if (!response.ok) {
                    // If response is not OK, try to parse JSON error message
                    return response.json().then(errorData => {
                        throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
                    }).catch(() => {
                        // If JSON parsing fails, throw a generic HTTP error
                        throw new Error(`HTTP error! status: ${response.status}`);
                    });
                }
                return response.json();
            })
            .then(data => {
                if (data.success) {
                    showToast('Comment added successfully!', 'success');
                    addCommentTextarea.value = ''; // Clear the textarea
                    
                    // Re-fetch and update comments after adding a new comment
                    const commentsListContainer = document.querySelector('.comments-list');
                    // The `data.comment_id` is not returned by `add_comment_ajax` view.
                    // Instead of fetching a single comment, we should re-render the entire comments section
                    // or reload the page to ensure all comments are up-to-date and ordered correctly.
                    // For now, let's reload the page for simplicity and correctness.
                    location.reload(); 

                } else {
                    showToast(data.message || 'Failed to add comment.', 'danger');
                }
            })
            .catch(error => {
                console.error('Error adding comment:', error);
                showToast(`An error occurred while adding comment: ${error.message}. Please try again.`, 'danger');
            });
        });
    }
});
