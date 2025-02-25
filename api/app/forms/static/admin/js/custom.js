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
