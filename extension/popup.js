// Popup script - handles user interactions in the extension popup

document.addEventListener('DOMContentLoaded', function () {
    const statusDiv = document.getElementById('status');
    const fillButton = document.getElementById('fillButton');
    const testButton = document.getElementById('testButton');
    const settingsLink = document.getElementById('settingsLink');

    // Open settings page
    settingsLink.addEventListener('click', function (e) {
        e.preventDefault();
        chrome.runtime.openOptionsPage();
    });

    // Test connection button
    testButton.addEventListener('click', function () {
        testConnection();
    });

    // Fill form button
    fillButton.addEventListener('click', function () {
        fillCurrentPage();
    });

    function showStatus(message, type) {
        statusDiv.textContent = message;
        statusDiv.className = 'status ' + type;
    }

    function testConnection() {
        showStatus('Testing connection...', 'info');

        chrome.storage.sync.get(['apiUrl', 'apiToken'], function (result) {
            if (!result.apiUrl || !result.apiToken) {
                showStatus('Please configure API settings first!', 'error');
                return;
            }

            fetch(`${result.apiUrl}/ext/profile?token=${result.apiToken}`)
                .then(response => {
                    if (response.ok) {
                        return response.json();
                    } else {
                        throw new Error('Invalid token or API error');
                    }
                })
                .then(data => {
                    showStatus('Connection successful! ✓', 'success');
                    console.log('Profile data:', data);
                })
                .catch(error => {
                    showStatus('Connection failed! Check settings.', 'error');
                    console.error('Error:', error);
                });
        });
    }

    function fillCurrentPage() {
        showStatus('Filling form...', 'info');

        chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
            chrome.tabs.sendMessage(tabs[0].id, { action: "fillForm" }, function (response) {
                if (chrome.runtime.lastError) {
                    showStatus('Error: Could not fill form', 'error');
                } else if (response && response.success) {
                    showStatus('Form filled successfully! ✓', 'success');
                } else {
                    showStatus('No fillable fields found', 'info');
                }
            });
        });
    }

    // Check settings on load
    chrome.storage.sync.get(['apiUrl', 'apiToken'], function (result) {
        if (!result.apiUrl || !result.apiToken) {
            showStatus('Please configure settings first!', 'error');
            fillButton.disabled = true;
            testButton.disabled = true;
        }
    });
});
