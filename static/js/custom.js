document.addEventListener("DOMContentLoaded", () => {
    const forms = document.querySelectorAll('[data-enter-navigation="true"]');

    forms.forEach((form) => {
        const focusableSelector = "input, select, textarea, button, a[href]";
        form.addEventListener("keydown", (event) => {
            if (event.key !== "Enter" || event.target.tagName === "TEXTAREA") {
                return;
            }

            const fields = Array.from(form.querySelectorAll(focusableSelector))
                .filter((element) => !element.disabled && element.offsetParent !== null);
            const currentIndex = fields.indexOf(event.target);

            if (currentIndex >= 0 && currentIndex < fields.length - 1) {
                event.preventDefault();
                fields[currentIndex + 1].focus();
            }
        });
    });
});
