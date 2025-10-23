// Function to handle review column type changes and show/hide metadata field
function handleReviewColumnTypeChange(typeSelect) {
    var selectedValue = typeSelect.value;

    // Find the closest row (for inline formsets)
    var row = typeSelect.closest('tr') || typeSelect.closest('.form-row');
    if (!row) return;

    // Find the metadata field in this row
    var metadataField = row.querySelector('.field-metadata') ||
                        row.querySelector('[class*="field-metadata"]') ||
                        row.querySelector('[name$="metadata"]')?.closest('td, .form-row');

    if (metadataField) {
        // Show metadata field only for 'select' type
        var showMetadata = selectedValue === 'select';
        metadataField.style.display = showMetadata ? '' : 'none';
    }
}

// Initialize on DOM ready
document.addEventListener("DOMContentLoaded", function() {
    // Handle existing rows
    initializeReviewColumnHandlers();

    // Watch for new rows being added (Django inline formsets)
    observeInlineFormsetChanges();
});

function initializeReviewColumnHandlers() {
    // Find all type selects in ReviewColumn inlines
    var typeSelects = document.querySelectorAll('select[name*="columns"][name$="type"], select[id*="columns"][id$="type"]');

    typeSelects.forEach(function(typeSelect) {
        // Set initial state
        handleReviewColumnTypeChange(typeSelect);

        // Add change event listener
        typeSelect.addEventListener('change', function() {
            handleReviewColumnTypeChange(this);
        });
    });
}

function observeInlineFormsetChanges() {
    // Watch for dynamically added inline forms
    var inlineContainer = document.querySelector('.inline-group');
    if (!inlineContainer) return;

    var observer = new MutationObserver(function(mutations) {
        mutations.forEach(function(mutation) {
            if (mutation.addedNodes.length > 0) {
                // Re-initialize handlers when new rows are added
                setTimeout(initializeReviewColumnHandlers, 100);
            }
        });
    });

    observer.observe(inlineContainer, {
        childList: true,
        subtree: true
    });
}
