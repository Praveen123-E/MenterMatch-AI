/**
 * Mentor Match AI - Client-side Utilities
 * Tag Chip Manager, Image Preview, Password Visibility Toggle
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Initialize Tag Input Handlers
    initTagInputs();

    // 2. Initialize Image Previews
    initImagePreviews();

    // 3. Initialize Password Toggles
    initPasswordToggles();
});

/**
 * Initializes interactive Tag Input components
 */
function initTagInputs() {
    const tagContainers = document.querySelectorAll('[data-tag-input]');

    tagContainers.forEach(container => {
        const inputField = container.querySelector('.tag-input-field');
        const chipsWrapper = container.querySelector('.chips-wrapper');
        const hiddenInput = container.querySelector('.tag-hidden-input');
        const tagClass = container.dataset.tagClass || 'tag-chip';

        let tags = [];

        // Preload initial tags if any
        if (hiddenInput && hiddenInput.value) {
            tags = hiddenInput.value.split(',').map(t => t.strip ? t.strip() : t.trim()).filter(Boolean);
            renderChips();
        }

        function updateHiddenInput() {
            if (hiddenInput) {
                hiddenInput.value = tags.join(',');
            }
        }

        function addTag(tagName) {
            const clean = tagName.trim();
            if (!clean) return;
            if (!tags.some(t => t.toLowerCase() === clean.toLowerCase())) {
                tags.push(clean);
                renderChips();
                updateHiddenInput();
            }
            if (inputField) inputField.value = '';
        }

        function removeTag(index) {
            tags.splice(index, 1);
            renderChips();
            updateHiddenInput();
        }

        function renderChips() {
            chipsWrapper.innerHTML = '';
            tags.forEach((tag, idx) => {
                const chip = document.createElement('span');
                chip.className = tagClass;
                chip.innerHTML = `
                    ${escapeHtml(tag)}
                    <span class="remove-tag" data-index="${idx}">&times;</span>
                `;
                chip.querySelector('.remove-tag').addEventListener('click', (e) => {
                    e.stopPropagation();
                    removeTag(idx);
                });
                chipsWrapper.appendChild(chip);
            });
        }

        if (inputField) {
            inputField.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ',') {
                    e.preventDefault();
                    addTag(inputField.value);
                } else if (e.key === 'Backspace' && !inputField.value && tags.length > 0) {
                    removeTag(tags.length - 1);
                }
            });

            inputField.addEventListener('blur', () => {
                if (inputField.value.trim()) {
                    addTag(inputField.value);
                }
            });
        }

        // Attach Quick Badges (Suggestions) if related
        const targetId = container.id;
        if (targetId) {
            const quickBadges = document.querySelectorAll(`[data-for-tags="${targetId}"] .quick-badge`);
            quickBadges.forEach(badge => {
                badge.addEventListener('click', () => {
                    const val = badge.dataset.value || badge.innerText.trim();
                    addTag(val);
                });
            });
        }
    });
}

/**
 * Initializes Avatar/Image preview
 */
function initImagePreviews() {
    const fileInputs = document.querySelectorAll('input[type="file"][data-preview-target]');
    
    fileInputs.forEach(input => {
        const targetSelector = input.dataset.previewTarget;
        const previewImg = document.querySelector(targetSelector);
        const iconPlaceholder = input.parentElement.querySelector('.avatar-placeholder-icon');

        input.addEventListener('change', () => {
            const file = input.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    if (previewImg) {
                        previewImg.src = e.target.result;
                        previewImg.style.display = 'block';
                    }
                    if (iconPlaceholder) {
                        iconPlaceholder.style.display = 'none';
                    }
                };
                reader.readAsDataURL(file);
            }
        });
    });
}

/**
 * Password show/hide toggle
 */
function initPasswordToggles() {
    const toggleBtns = document.querySelectorAll('[data-password-toggle]');
    toggleBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.dataset.passwordToggle;
            const input = document.getElementById(targetId);
            if (input) {
                if (input.type === 'password') {
                    input.type = 'text';
                    btn.innerHTML = '<i class="bi bi-eye-slash"></i>';
                } else {
                    input.type = 'password';
                    btn.innerHTML = '<i class="bi bi-eye"></i>';
                }
            }
        });
    });
}

function escapeHtml(str) {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
}
