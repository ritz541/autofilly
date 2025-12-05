// Background script for Autofilly extension
// Currently not used, but can be extended for background tasks

chrome.runtime.onInstalled.addListener(function () {
    console.log('Autofilly extension installed');
});

// Listen for extension icon clicks
chrome.action.onClicked.addListener(function (tab) {
    // This will open the popup automatically
    // No additional action needed
});
