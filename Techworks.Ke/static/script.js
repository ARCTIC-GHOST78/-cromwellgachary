const loader = document.getElementById("page-loader");

function showPageLoader() {
    if (!loader) return;
    loader.hidden = false;
    loader.setAttribute("aria-hidden", "false");
    requestAnimationFrame(() => loader.classList.add("is-visible"));
}

function hidePageLoader() {
    if (!loader) return;
    loader.classList.remove("is-visible");
    loader.setAttribute("aria-hidden", "true");
    window.setTimeout(() => { loader.hidden = true; }, 280);
}

if (document.readyState === "complete") {
    hidePageLoader();
} else {
    window.addEventListener("load", hidePageLoader, { once: true });
}

window.addEventListener("pageshow", hidePageLoader);

document.addEventListener("click", (event) => {
    const button = event.target.closest?.(".project-button");
    if (button) {
        const card = button.closest(".project-card");
        const detailsId = button.getAttribute("aria-controls");
        const details = detailsId ? document.getElementById(detailsId) : null;
        if (!card || !details) return;

        const willExpand = button.getAttribute("aria-expanded") !== "true";
        button.setAttribute("aria-expanded", String(willExpand));
        button.textContent = willExpand ? "Hide Project" : "View Project";
        card.classList.toggle("project-selected", willExpand);
        details.hidden = !willExpand;
        return;
    }

    const link = event.target.closest?.("a[href]");
    if (!link || event.defaultPrevented || link.target === "_blank" || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const destination = new URL(link.href, window.location.href);
    if (destination.origin !== window.location.origin || destination.pathname === window.location.pathname || link.hash && destination.pathname === window.location.pathname) return;

    event.preventDefault();
    showPageLoader();
    window.setTimeout(() => window.location.assign(destination.href), 160);
});

document.addEventListener("submit", (event) => {
    if (event.target.checkValidity()) showPageLoader();
});
