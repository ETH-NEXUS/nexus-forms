(function() {
    'use strict';

    // Initialize widget when DOM is ready
    function initSelectOptionsWidget() {
        const widgets = document.querySelectorAll('.select-options-widget');
        widgets.forEach(widget => {
            if (!widget.dataset.initialized) {
                setupWidget(widget);
                widget.dataset.initialized = 'true';
            }
        });
    }

    function setupWidget(widget) {
        const hiddenInput = widget.querySelector('input[type="hidden"]');
        const optionsList = widget.querySelector('.options-list');
        const addButton = widget.querySelector('.add-option-btn');
        const template = widget.querySelector('.option-template');

        // Parse initial value
        let options = [];
        try {
            const value = hiddenInput.value;
            if (value) {
                const parsed = JSON.parse(value);
                options = Array.isArray(parsed) ? parsed : (parsed.options || []);
            }
        } catch (e) {
            console.error('Failed to parse initial options:', e);
        }

        // Render initial options
        options.forEach(option => {
            addOptionElement(option.label, option.value);
        });

        // Add button click handler
        addButton.addEventListener('click', function(e) {
            e.preventDefault();
            addOptionElement('', '');
        });

        function addOptionElement(label, value) {
            const optionElement = template.content.cloneNode(true);
            const optionItem = optionElement.querySelector('.option-item');

            const labelInput = optionElement.querySelector('.option-label');
            const valueInput = optionElement.querySelector('.option-value');
            const removeBtn = optionElement.querySelector('.remove-option-btn');

            labelInput.value = label || '';
            valueInput.value = value || '';

            // Update hidden input when values change
            labelInput.addEventListener('input', updateHiddenInput);
            valueInput.addEventListener('input', updateHiddenInput);

            // Auto-fill value from label if value is empty
            labelInput.addEventListener('blur', function() {
                if (!valueInput.value && labelInput.value) {
                    valueInput.value = labelInput.value
                        .toLowerCase()
                        .replace(/[^a-z0-9]+/g, '_')
                        .replace(/^_+|_+$/g, '');
                    updateHiddenInput();
                }
            });

            // Remove button handler
            removeBtn.addEventListener('click', function(e) {
                e.preventDefault();
                optionItem.remove();
                updateHiddenInput();
            });

            // Make items sortable with drag and drop
            const dragHandle = optionElement.querySelector('.drag-handle');
            dragHandle.addEventListener('mousedown', function(e) {
                e.preventDefault();
                startDrag(optionItem);
            });

            optionsList.appendChild(optionElement);
        }

        function updateHiddenInput() {
            const options = [];
            const items = optionsList.querySelectorAll('.option-item');

            items.forEach(item => {
                const label = item.querySelector('.option-label').value;
                const value = item.querySelector('.option-value').value;

                if (label && value) {
                    options.push({ label, value });
                }
            });

            hiddenInput.value = JSON.stringify({ options });
        }

        // Simple drag and drop implementation
        let draggedItem = null;

        function startDrag(item) {
            draggedItem = item;
            item.classList.add('dragging');

            document.addEventListener('mousemove', onMouseMove);
            document.addEventListener('mouseup', onMouseUp);
        }

        function onMouseMove(e) {
            if (!draggedItem) return;

            const items = Array.from(optionsList.querySelectorAll('.option-item'));
            const afterElement = getDragAfterElement(optionsList, e.clientY);

            if (afterElement == null) {
                optionsList.appendChild(draggedItem);
            } else {
                optionsList.insertBefore(draggedItem, afterElement);
            }
        }

        function onMouseUp() {
            if (draggedItem) {
                draggedItem.classList.remove('dragging');
                draggedItem = null;
                updateHiddenInput();
            }
            document.removeEventListener('mousemove', onMouseMove);
            document.removeEventListener('mouseup', onMouseUp);
        }

        function getDragAfterElement(container, y) {
            const draggableElements = [...container.querySelectorAll('.option-item:not(.dragging)')];

            return draggableElements.reduce((closest, child) => {
                const box = child.getBoundingClientRect();
                const offset = y - box.top - box.height / 2;

                if (offset < 0 && offset > closest.offset) {
                    return { offset: offset, element: child };
                } else {
                    return closest;
                }
            }, { offset: Number.NEGATIVE_INFINITY }).element;
        }
    }

    // Initialize on DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initSelectOptionsWidget);
    } else {
        initSelectOptionsWidget();
    }

    // Re-initialize when new inline forms are added (for inline admin)
    document.addEventListener('formset:added', initSelectOptionsWidget);

    // For Django 4.1+ inline formsets
    if (typeof django !== 'undefined' && django.jQuery) {
        django.jQuery(document).on('formset:added', function() {
            initSelectOptionsWidget();
        });
    }
})();
