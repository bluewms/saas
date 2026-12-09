import { getInputs } from "@saas_apps/js/saas_apps";

function setupBlueWmsWebsite() {
    const toggle = document.querySelector("[data-blue-menu-toggle]");
    const menu = document.querySelector(".o_blue_site_menu");
    if (toggle && menu) {
        toggle.addEventListener("click", () => {
            const open = toggle.getAttribute("aria-expanded") !== "true";
            toggle.setAttribute("aria-expanded", String(open));
            menu.classList.toggle("is_open", open);
        });
        menu.addEventListener("click", (event) => {
            if (event.target.closest("a")) {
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
                active ? "已选择此套餐" : "点击选择套餐";
        }
        pricing.querySelector("[data-blue-period-label]").textContent =
            period === "year" ? "年" : "月";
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
    pricing.querySelector('[data-period="month"]').click();
    updatePresentation();
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setupBlueWmsWebsite);
} else {
    setupBlueWmsWebsite();
}
