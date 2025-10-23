// Function to handle question type changes and show/hide relevant fields
function handleQuestionTypeChange(select) {
    var selectedValue = select.value;

    // Try multiple selectors to find the field containers
    var fileTypesDiv = document.querySelector('.field-allowed_file_types') ||
                       document.querySelector('[class*="allowed_file_types"]');
    var metadataDiv = document.querySelector('.field-metadata') ||
                      document.querySelector('[class*="field-metadata"]');

    if (fileTypesDiv) {
        var showFileTypes = selectedValue === 'file';
        fileTypesDiv.style.display = showFileTypes ? '' : 'none';
    }

    if (metadataDiv) {
        // Show metadata field only for single_select and multiple_select
        var showMetadata = ['single_select', 'multiple_select'].includes(selectedValue);
        metadataDiv.style.display = showMetadata ? '' : 'none';
    }
}

document.addEventListener("DOMContentLoaded", function() {
    // Use a slight delay to ensure that all editors are fully rendered and visible.
    setTimeout(function() {
        // Loop over each CodeMirror element inside an EasyMDE container.
        document.querySelectorAll('.EasyMDEContainer .CodeMirror').forEach(function(cmEl) {
            // If CodeMirror has attached the instance to the DOM element, refresh it.
            if (cmEl.CodeMirror) {
                cmEl.CodeMirror.refresh();
            }
        });
    }, 100); // Increase the delay if necessary.

    // Initialize question type field visibility on page load
    var typeSelect = document.querySelector('#id_type');
    if (typeSelect) {
        // Set initial state
        handleQuestionTypeChange(typeSelect);

        // Add change event listener
        typeSelect.addEventListener('change', function() {
            handleQuestionTypeChange(this);
        });
    }
});

document.addEventListener("DOMContentLoaded", function() {
  setTimeout(function() {
    // Determine the correct cursor color based on dark mode.
    var isDark = document.body.classList.contains("dark-mode");
    var cursorColor = isDark ? "#fff" : "#000";

    // Apply the style to all CodeMirror cursor elements.
    document.querySelectorAll(".CodeMirror-cursor").forEach(function(cursor) {
      cursor.style.borderLeft = "1px solid " + cursorColor;
    });
  }, 50); // adjust delay if needed
});
