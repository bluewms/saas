import { getInputs } from "@saas_apps/js/saas_apps";

function setupBlueWmsWebsite() {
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

    const pricing = document.querySelector(".o_blue_site_pricing");
    if (!pricing) {
        return;
    }
    const packages = [...pricing.querySelectorAll(".package")];
    const periods = [...pricing.querySelectorAll(".switch-period")];
    function updatePresentation() {
        const { period, chosen_package_id: selected } = getInputs();
        for (const button of periods) {
            const active = button.dataset.period === period;
            button.classList.toggle("active", active);
            button.setAttribute("aria-pressed", String(active));
        }
        for (const card of packages) {
            const active = card.dataset.packageId === selected;
            card.setAttribute("aria-pressed", String(active));
            card.querySelector(".o_blue_site_package_selection").textContent =
                pricing.querySelector(active ? "[data-blue-selected-label]" : "[data-blue-select-label]").textContent;
        }
        pricing.querySelector("[data-blue-period-label]").textContent =
            pricing.querySelector(`[data-blue-period-text="${period}"]`).textContent;
    }
    for (const button of periods) {
        button.addEventListener("click", updatePresentation);
    }
    for (const card of packages) {
        card.addEventListener("click", updatePresentation);
        card.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                card.click();
            }
        });
    }
    if (packages.length === 1) {
        packages[0].click();
    }
    const initialPeriod = new URLSearchParams(location.search).get("period") === "year" ? "year" : "month";
    pricing.querySelector(`[data-period="${initialPeriod}"]`).click();
    function keepSelection() {
        const inputs = getInputs();
        const address = new URL(location.href);
        address.searchParams.set("users", String(inputs.user_cnt));
        address.searchParams.set("period", inputs.period);
        history.replaceState(null, "", address);
    }
    for (const element of pricing.querySelectorAll(".switch-period, #plus-user, #minus-user")) {
        element.addEventListener("click", keepSelection);
    }
    pricing.querySelector("#users").addEventListener("input", keepSelection);
    updatePresentation();
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setupBlueWmsWebsite);
} else {
    setupBlueWmsWebsite();
}
