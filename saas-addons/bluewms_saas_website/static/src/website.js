import { getInputs } from "@saas_apps/js/saas_apps";

function setupBlueWmsPricing() {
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
    document.addEventListener("DOMContentLoaded", setupBlueWmsPricing);
} else {
    setupBlueWmsPricing();
}
