function hideAlertAfterDelay() {
    const alertMsg = document.getElementById('add-cart-msg');
    if (alertMsg.style.display === 'block') {
        setTimeout(() => {
            alertMsg.style.display = 'none';
        }, 3000); // 3 seconds
    }
}

function getPdfContent() {
    const form = document.getElementById('searchForm');
    const formData = new FormData(form);
    const searchField = formData.get('search_field');
    const searchValue = formData.get('search_value');
    const iframe = document.getElementById('pdfPreview');
    const alertMsg = document.getElementById('add-cart-msg');

    fetch('/get_attachment_by_field', {
        method: 'POST',
        body: formData
    }).then(response => response.text()).then(data => {
        if (data.includes('No certificate or report was found with this number')) {
            alertMsg.style.display = 'block';
            hideAlertAfterDelay(); // Call the hide function
            iframe.src = '';
        } else {
            alertMsg.style.display = 'none'; // Hide the alert if a record is found
            iframe.src = data;
        }
    });
}
