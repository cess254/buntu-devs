document.addEventListener("DOMContentLoaded", function() {
    const addCommentTextarea = document.getElementById('addCommentTextarea');
    const addCommentButton = document.querySelector('.add-comment-button');
    const commentVisibilityToggle = document.getElementById('commentVisibilityToggle');
    const commentsList = document.querySelector('.comments-list'); // Assuming this exists to append new comments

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

    if (addCommentButton && addCommentTextarea && commentVisibilityToggle) {
        addCommentButton.addEventListener('click', function() {
            const ticketId = addCommentTextarea.dataset.ticketId;
            const content = addCommentTextarea.value.trim();
            const isPublic = commentVisibilityToggle.checked;

            if (!content) {
                alert('Comment cannot be empty.');
                return;
            }

            const formData = new FormData();
            formData.append('content', content);
            formData.append('is_public', isPublic ? 'on' : 'off'); // Send 'on' or 'off' to match Django view
            formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));

            fetch(`/employee/tickets/${ticketId}/`, {
                method: 'POST',
                body: formData,
                // No 'Content-Type' header needed for FormData, browser sets it automatically
            })
            .then(response => {
                if (!response.ok) {
                    // If response is not OK, try to read it as text for more detailed error
                    return response.text().then(text => { throw new Error(text) });
                }
                return response.text(); // Expecting a redirect, so text is fine
            })
            .then(text => {
                // Assuming a successful comment submission results in a page reload
                // or a redirect, which will refresh the comments.
                // If the view returns a JSON response, this would need to be adjusted.
                window.location.reload(); 
            })
            .catch(error => {
                console.error('Error adding comment:', error);
                alert('Failed to add comment. Please try again.');
            });
        });
    }
});
