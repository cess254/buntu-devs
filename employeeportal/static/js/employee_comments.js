document.addEventListener("DOMContentLoaded", function() {
    // Helper to get CSRF token
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie) {
            document.cookie.split(';').forEach(cookie => {
                const trimmed = cookie.trim();
                if (trimmed.startsWith(name + '=')) {
                    cookieValue = decodeURIComponent(trimmed.substring(name.length + 1));
                }
            });
        }
        return cookieValue;
    }

    // Function to show Bootstrap Toasts
    function showToast(message, type = 'success') {
        const toastContainer = document.body;
        const bgColorClass = type === 'success' ? 'bg-success' : (type === 'danger' ? 'bg-danger' : 'bg-info');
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

    // --- Add Comment Form (Employee Portal Specific) ---
    const employeeAddCommentTextarea = document.getElementById('addCommentTextarea'); // Reusing ID from partial
    const employeeAddCommentButton = document.querySelector('.add-comment-button'); // Reusing class from partial
    const employeeCommentVisibilityToggle = document.getElementById('commentVisibilityToggle'); // Reusing ID from partial

    if (employeeAddCommentButton && employeeAddCommentTextarea && employeeCommentVisibilityToggle) {
        employeeAddCommentButton.addEventListener('click', function() {
            const ticketId = employeeAddCommentTextarea.dataset.ticketId;
            const content = employeeAddCommentTextarea.value.trim();
            const isPublic = employeeCommentVisibilityToggle.checked;

            if (!content) {
                showToast('Comment cannot be empty.', 'danger');
                return;
            }

            const formData = new FormData();
            formData.append('content', content);
            formData.append('is_public', isPublic ? 'on' : 'off');
            formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));

            fetch(`/employee/tickets/${ticketId}/add_comment/`, { // Employee-specific endpoint
                method: 'POST',
                body: formData,
            })
            .then(response => {
                if (!response.ok) {
                    return response.text().then(text => { throw new Error(text) });
                }
                return response.text();
            })
            .then(text => {
                window.location.reload(); // Reload to show new comment
            })
            .catch(error => {
                console.error('Error adding comment:', error);
                showToast('Failed to add comment. Please try again.', 'danger');
            });
        });
    }

    // --- Comment Actions (Like, Bookmark, Pin) for Employee Portal ---
    document.querySelectorAll('.comment-action.like-button').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const commentId = this.dataset.commentId;
            fetch(`/employee/comments/${commentId}/toggle_like/`, { // Employee-specific endpoint
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const icon = this.querySelector('i');
                    const countSpan = this.querySelector('.like-count');
                    if (data.is_liked) {
                        icon.classList.remove('bi-hand-thumbs-up');
                        icon.classList.add('bi-hand-thumbs-up-fill', 'text-primary');
                    } else {
                        icon.classList.remove('bi-hand-thumbs-up-fill', 'text-primary');
                        icon.classList.add('bi-hand-thumbs-up');
                    }
                    if (countSpan) {
                        countSpan.textContent = data.likes_count;
                    }
                    showToast(data.message, 'success');
                } else {
                    showToast(data.message, 'danger');
                }
            })
            .catch(error => {
                console.error('Error toggling like:', error);
                showToast('An error occurred while toggling like.', 'danger');
            });
        });
    });

    document.querySelectorAll('.comment-action.bookmark-button').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const commentId = this.dataset.commentId;
            fetch(`/employee/comments/${commentId}/toggle_bookmark/`, { // Employee-specific endpoint
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const icon = this.querySelector('i');
                    if (data.is_bookmarked) {
                        icon.classList.remove('bi-bookmark');
                        icon.classList.add('bi-bookmark-fill', 'text-primary');
                    } else {
                        icon.classList.remove('bi-bookmark-fill', 'text-primary');
                        icon.classList.add('bi-bookmark');
                    }
                    showToast(data.message, 'success');
                } else {
                    showToast(data.message, 'danger');
                }
            })
            .catch(error => {
                console.error('Error toggling bookmark:', error);
                showToast('An error occurred while toggling bookmark.', 'danger');
            });
        });
    });

    document.querySelectorAll('.comment-action.pin-comment-button').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const commentId = this.dataset.commentId;
            const isPinned = this.dataset.isPinned === 'true';
            const action = isPinned ? 'unpin' : 'pin';

            fetch(`/employee/comments/${commentId}/${action}/`, { // Employee-specific endpoint
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken'),
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({})
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const icon = this.querySelector('i');
                    const commentElement = document.getElementById(`comment-${commentId}`);
                    if (data.is_pinned) {
                        icon.classList.remove('bi-pin');
                        icon.classList.add('bi-pin-fill', 'text-primary');
                        commentElement.classList.add('pinned-comment-border');
                        this.dataset.isPinned = 'true';
                    } else {
                        icon.classList.remove('bi-pin-fill', 'text-primary');
                        icon.classList.add('bi-pin');
                        commentElement.classList.remove('pinned-comment-border');
                        this.dataset.isPinned = 'false';
                    }
                    showToast(data.message, 'success');
                } else {
                    showToast(data.message, 'danger');
                }
            })
            .catch(error => {
                console.error('Error toggling pin:', error);
                showToast('An error occurred while toggling pin.', 'danger');
            });
        });
    });

    // --- Reply Functionality (Employee Portal Specific) ---
    document.querySelectorAll('.comment-action.reply-button').forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const commentId = this.dataset.commentId;
            const replyForm = document.querySelector(`.reply-form[data-comment-id="${commentId}"]`);
            if (replyForm) {
                replyForm.style.display = 'block';
                replyForm.querySelector('.reply-textarea').focus();
            }
        });
    });

    document.querySelectorAll('.cancel-reply-button').forEach(button => {
        button.addEventListener('click', function() {
            const replyForm = this.closest('.reply-form');
            if (replyForm) {
                replyForm.style.display = 'none';
                replyForm.querySelector('.reply-textarea').value = '';
            }
        });
    });

    document.querySelectorAll('.post-reply-button').forEach(button => {
        button.addEventListener('click', function() {
            const replyForm = this.closest('.reply-form');
            const parentCommentId = replyForm.dataset.commentId;
            const replyContent = replyForm.querySelector('.reply-textarea').value.trim();
            const ticketId = employeeAddCommentTextarea.dataset.ticketId; // Get ticketId from the main comment form

            if (!replyContent) {
                showToast('Reply cannot be empty.', 'danger');
                return;
            }

            const formData = new FormData();
            formData.append('content', replyContent);
            formData.append('parent_comment_id', parentCommentId);
            formData.append('is_public', 'on'); // Replies are typically public
            formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));

            fetch(`/employee/tickets/${ticketId}/add_comment/`, { // Reusing add_comment endpoint for replies
                method: 'POST',
                body: formData,
            })
            .then(response => {
                if (!response.ok) {
                    return response.text().then(text => { throw new Error(text) });
                }
                return response.text();
            })
            .then(text => {
                window.location.reload(); // Reload to show new comment
            })
            .catch(error => {
                console.error('Error adding reply:', error);
                showToast('Failed to add reply. Please try again.', 'danger');
            });
        });
    });
});
