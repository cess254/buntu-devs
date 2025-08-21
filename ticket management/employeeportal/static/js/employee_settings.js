document.addEventListener('DOMContentLoaded', function() {
    const urlParams = new URLSearchParams(window.location.search);
    const activeTab = urlParams.get('tab');

    if (activeTab) {
        // Deactivate all tabs and their corresponding list items first
        document.querySelectorAll('.list-group-item-action').forEach(item => {
            item.classList.remove('active');
            item.setAttribute('aria-selected', 'false');
        });
        document.querySelectorAll('.tab-pane').forEach(pane => {
            pane.classList.remove('show', 'active');
        });

        // Activate the requested tab and its list item
        const listItem = document.getElementById(activeTab + '-list');
        const tabPane = document.getElementById(activeTab);

        if (listItem && tabPane) {
            listItem.classList.add('active');
            listItem.setAttribute('aria-selected', 'true');
            tabPane.classList.add('show', 'active');
        } else {
            // Fallback to default if tab not found (e.g., account-security)
            document.getElementById('account-security-list').classList.add('active');
            document.getElementById('account-security').classList.add('show', 'active');
        }
    }
});
