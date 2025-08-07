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
});
