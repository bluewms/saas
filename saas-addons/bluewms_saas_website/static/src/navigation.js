function setupSlides(container) {
    const slides = [...container.querySelectorAll("[data-blue-slide]")];
    const pages = [...container.querySelectorAll("[data-blue-index]")];
    let selected = 0;

    async function show(index) {
        const target = (index + slides.length) % slides.length;
        selected = target;
        const picture = slides[target].querySelector("img");
        picture.loading = "eager";
        try {
            await picture.decode();
        } catch {
            // The text and product links remain usable if an image fails.
        }
        if (target !== selected) {
            return;
        }
        slides.forEach((slide, i) => {
            slide.hidden = i !== selected;
            pages[i].setAttribute("aria-pressed", String(i === selected));
        });
    }

    pages.forEach((page, i) => page.addEventListener("click", () => show(i)));
    for (const button of container.querySelectorAll("[data-blue-step]")) {
        button.addEventListener("click", () => show(selected + Number(button.dataset.blueStep)));
    }
    container.addEventListener("keydown", (event) => {
        if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
            event.preventDefault();
            show(selected + (event.key === "ArrowLeft" ? -1 : 1));
            pages[selected].focus();
        }
    });
}

function setupBlueWmsNavigation() {
    document.querySelectorAll("[data-blue-slides]").forEach(setupSlides);
    const toggle = document.querySelector("[data-blue-menu-toggle]");
    const menu = document.querySelector(".o_blue_site_menu");
    const groups = [...document.querySelectorAll(".o_blue_site_nav_group")];
    function closeSubmenus(except) {
        for (const group of groups) {
            if (group === except) { continue; }
            group.querySelector("[data-blue-submenu-toggle]").setAttribute("aria-expanded", "false");
            group.querySelector(".o_blue_site_submenu").hidden = true;
        }
    }
    for (const group of groups) {
        const button = group.querySelector("[data-blue-submenu-toggle]");
        const submenu = group.querySelector(".o_blue_site_submenu");
        button.addEventListener("click", () => {
            const open = button.getAttribute("aria-expanded") !== "true";
            closeSubmenus(group);
            button.setAttribute("aria-expanded", String(open));
            submenu.hidden = !open;
        });
        group.addEventListener("keydown", (event) => {
            if (event.key === "Escape") {
                closeSubmenus();
                button.focus();
            }
        });
    }
    document.addEventListener("click", (event) => {
        if (!event.target.closest(".o_blue_site_nav_group")) { closeSubmenus(); }
    });
    if (toggle && menu) {
        toggle.addEventListener("click", () => {
            const open = toggle.getAttribute("aria-expanded") !== "true";
            toggle.setAttribute("aria-expanded", String(open));
            menu.classList.toggle("is_open", open);
            if (!open) { closeSubmenus(); }
        });
        menu.addEventListener("click", (event) => {
            if (event.target.closest("a")) {
                closeSubmenus();
                toggle.setAttribute("aria-expanded", "false");
                menu.classList.remove("is_open");
            }
        });
    }
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setupBlueWmsNavigation);
} else {
    setupBlueWmsNavigation();
}
