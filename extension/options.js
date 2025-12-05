// Options page script - handles saving/loading extension settings

document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('settingsForm');
    const apiUrlInput = document.getElementById('apiUrl');
    const apiTokenInput = document.getElementById('apiToken');
    const statusDiv = document.getElementById('status');

    // Load saved settings
    chrome.storage.sync.get(['apiUrl', 'apiToken'], function (result) {
        if (result.apiUrl) {
            apiUrlInput.value = result.apiUrl;
        }
        if (result.apiToken) {
            apiTokenInput.value = result.apiToken;
        }
    });

    // Save settings
    form.addEventListener('submit', function (e) {
        e.preventDefault();

        const apiUrl = apiUrlInput.value.trim();
        const apiToken = apiTokenInput.value.trim();

        if (!apiUrl || !apiToken) {
            showStatus('Please fill in all fields', 'error');
            return;
        }

        chrome.storage.sync.set({
            apiUrl: apiUrl,
            apiToken: apiToken
        }, function () {
            showStatus('Settings saved successfully!', 'success');

            // Test the API connection
            testConnection(apiUrl, apiToken);
        });
    });

    function showStatus(message, type) {
        statusDiv.textContent = message;
        statusDiv.className = 'status ' + type;

        setTimeout(() => {
            statusDiv.className = 'status';
        }, 3000);
    }

    function testConnection(apiUrl, apiToken) {
        fetch(`${apiUrl}/ext/profile?token=${apiToken}`)
            .then(response => {
                if (response.ok) {
                    return response.json();
                } else {
                    throw new Error('Invalid token or API error');
                }
            })
            .then(data => {
                console.log('Profile data loaded successfully:', data);
                showStatus('Settings saved and API connection verified!', 'success');
            })
            .catch(error => {
                console.error('API test failed:', error);
                showStatus('Settings saved but could not verify API connection. Check your token.', 'error');
            });
    }
});
