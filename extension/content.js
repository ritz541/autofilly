// Content script - runs on web pages to autofill forms

let profileData = null;

// Load profile data from API
async function loadProfileData() {
    return new Promise((resolve, reject) => {
        chrome.storage.sync.get(['apiUrl', 'apiToken'], async function (result) {
            if (!result.apiUrl || !result.apiToken) {
                reject('No API settings configured');
                return;
            }

            try {
                const response = await fetch(`${result.apiUrl}/ext/profile?token=${result.apiToken}`);
                if (response.ok) {
                    const data = await response.json();
                    profileData = data;
                    resolve(data);
                } else {
                    reject('API error');
                }
            } catch (error) {
                reject(error);
            }
        });
    });
}

// Field mappings - common field names/IDs used in job applications
const FIELD_MAPPINGS = {
    name: ['name', 'fullname', 'full_name', 'full-name', 'applicant_name', 'your_name'],
    email: ['email', 'email_address', 'e-mail', 'mail'],
    phone: ['phone', 'telephone', 'mobile', 'phone_number', 'tel'],
    location: ['location', 'city', 'address', 'location_city'],
    headline: ['headline', 'title', 'job_title', 'professional_title'],
    about: ['about', 'summary', 'bio', 'biography', 'cover_letter', 'introduction'],
    github: ['github', 'github_url', 'github_link'],
    linkedin: ['linkedin', 'linkedin_url', 'linkedin_link'],
    portfolio: ['portfolio', 'website', 'portfolio_url', 'personal_website']
};

// Fill a field with data
function fillField(field, value) {
    if (!value) return false;

    // Set the value
    field.value = value;

    // Trigger change events to ensure the website's JavaScript picks up the change
    field.dispatchEvent(new Event('input', { bubbles: true }));
    field.dispatchEvent(new Event('change', { bubbles: true }));

    return true;
}

// Find and fill fields on the page
function autofillForm() {
    if (!profileData) {
        console.log('No profile data available');
        return 0;
    }

    let fieldsChanged = 0;
    const inputs = document.querySelectorAll('input, textarea');

    inputs.forEach(input => {
        const id = (input.id || '').toLowerCase();
        const name = (input.name || '').toLowerCase();
        const placeholder = (input.placeholder || '').toLowerCase();
        const label = findLabelForInput(input);

        const fieldText = `${id} ${name} ${placeholder} ${label}`.toLowerCase();

        // Match against profile data
        if (matchField(fieldText, FIELD_MAPPINGS.name) && profileData.full_name) {
            if (fillField(input, profileData.full_name)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.email) && profileData.email) {
            if (fillField(input, profileData.email)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.phone) && profileData.phone) {
            if (fillField(input, profileData.phone)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.location) && profileData.location) {
            if (fillField(input, profileData.location)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.headline) && profileData.headline) {
            if (fillField(input, profileData.headline)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.about) && profileData.about) {
            if (fillField(input, profileData.about)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.github) && profileData.github_url) {
            if (fillField(input, profileData.github_url)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.linkedin) && profileData.linkedin_url) {
            if (fillField(input, profileData.linkedin_url)) fieldsChanged++;
        } else if (matchField(fieldText, FIELD_MAPPINGS.portfolio) && profileData.portfolio_url) {
            if (fillField(input, profileData.portfolio_url)) fieldsChanged++;
        }
    });

    console.log(`Autofilled ${fieldsChanged} fields`);
    return fieldsChanged;
}

// Check if a field matches any of the keywords
function matchField(fieldText, keywords) {
    return keywords.some(keyword => fieldText.includes(keyword));
}

// Find label text for an input
function findLabelForInput(input) {
    // Try to find label by 'for' attribute
    if (input.id) {
        const label = document.querySelector(`label[for="${input.id}"]`);
        if (label) return label.textContent;
    }

    // Try to find parent label
    const parentLabel = input.closest('label');
    if (parentLabel) return parentLabel.textContent;

    return '';
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener(function (request, sender, sendResponse) {
    if (request.action === "fillForm") {
        loadProfileData()
            .then(() => {
                const count = autofillForm();
                sendResponse({ success: true, count: count });
            })
            .catch(error => {
                console.error('Error loading profile:', error);
                sendResponse({ success: false, error: error });
            });
        return true; // Will respond asynchronously
    }
});

// Auto-load profile data when page loads (optional)
// Uncomment to automatically fill forms on page load
/*
document.addEventListener('DOMContentLoaded', function() {
    loadProfileData().then(() => {
        console.log('Profile data loaded');
    }).catch(error => {
        console.error('Failed to load profile:', error);
    });
});
*/
