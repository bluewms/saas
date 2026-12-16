function setupBlueCatalog() {
    const form = document.querySelector("#bc-order");
    if (!form) {
        return;
    }
    const { plan, period, users, scenes, licenses, days, pricelist_id: pricelist } = form.elements;
    const cards = [...form.querySelectorAll("[data-plan]")];
    const families = [...form.querySelectorAll("[data-family]")];
    const terms = [...form.querySelectorAll("[data-period]")];
    const trial = form.querySelector("#bc-trial");
    const trialUrl = new URL(trial.href);
    const format = new Intl.NumberFormat(document.documentElement.lang.replace("_", "-") || "en");
    const display = (price) => form.dataset.currency + " " + format.format(price);

    const familyOf = (code) => code.endsWith("-local") ? "local" : "cloud";
    const lastPlan = { cloud: "wms", local: "wms-local" };
    let lastPeriod = "month";

    function refresh(save) {
        const family = familyOf(plan.value);
        const local = family === "local";
        lastPlan[family] = plan.value;
        if (local) {
            period.value = "once";
        } else if (period.value === "once") {
            period.value = lastPeriod;
        } else {
            lastPeriod = period.value;
        }
        for (const tab of families) {
            const active = tab.dataset.family === family;
            tab.classList.toggle("active", active);
            tab.setAttribute("aria-pressed", active);
        }
        const dts = plan.value === "dts";
        const card = cards.find((item) => item.dataset.plan === plan.value);
        for (const item of cards) {
            item.hidden = familyOf(item.dataset.plan) !== family;
            item.setAttribute("aria-pressed", item === card);
        }
        for (const button of terms) {
            const active = button.dataset.period === period.value;
            button.classList.toggle("active", active);
            button.setAttribute("aria-pressed", active);
        }
        form.querySelector("#bc-name").textContent = card.querySelector("strong").textContent;
        for (const part of form.querySelectorAll("[data-part]")) {
            part.hidden = ![plan.value, family, local ? "local" : dts ? "dts" : "saas"].includes(part.dataset.part);
            const input = part.querySelector("input");
            if (input) {
                input.disabled = part.hidden;
                part.querySelector("[data-change='-1']").disabled = Number(input.value) <= Number(input.min);
            }
        }
        for (const term of form.querySelectorAll("[data-term]")) {
            term.hidden = term.dataset.term !== period.value;
        }
        const base = Number(card.dataset[period.value]);
        const rate = Number(card.dataset[period.value + "Unit"]);
        const units = local ? days : dts ? scenes : users;
        const quantity = Number(units.value);
        const copies = local ? Number(licenses.value) : 1;
        const valid = units.validity.valid && (!local || licenses.validity.valid);
        const multiplier = local ? " × " + copies : "";
        form.querySelector("#bc-base").textContent = valid ? display(base) + multiplier : "—";
        form.querySelector("#bc-seats").textContent = valid ? display(rate) + " × " + quantity : "—";
        form.querySelector("#bc-price").textContent = valid ? display(base * copies + rate * quantity) : "—";
        trialUrl.search = new URLSearchParams({
            saas_template_id: trial.dataset.package,
            period: period.value,
            max_users_limit: users.value,
            pricelist_id: pricelist.value,
        });
        trial.href = trialUrl.href;
        if (save && valid) {
            const url = new URL(location.href);
            url.searchParams.delete("warehouses");
            url.searchParams.delete("extra");
            for (const field of [plan, period, users, scenes, licenses, days]) {
                if (field.disabled) {
                    url.searchParams.delete(field.name);
                } else {
                    url.searchParams.set(field.name, field.value);
                }
            }
            history.replaceState(history.state, "", url);
            // Refresh the Odoo language links when the quote changes without a page load.
            for (const link of document.querySelectorAll('[data-blue-language][href^="/website/lang/"]')) {
                const switchUrl = new URL(link.href);
                const target = new URL(switchUrl.searchParams.get("r") || "/", location.origin);
                switchUrl.searchParams.set("r", target.pathname + url.search);
                link.setAttribute("href", switchUrl.pathname + switchUrl.search);
            }
        }
    }
    form.addEventListener("click", (event) => {
        const button = event.target.closest("button[type=button]");
        if (!button) {
            return;
        }
        if (button.dataset.family) {
            const family = button.dataset.family;
            const available = cards.filter((item) => familyOf(item.dataset.plan) === family);
            const chosen = available.find((item) => item.dataset.plan === lastPlan[family]) || available[0];
            if (!chosen) {
                return;
            }
            plan.value = chosen.dataset.plan;
        } else if (button.dataset.plan) {
            plan.value = button.dataset.plan;
        } else if (button.dataset.period) {
            period.value = button.dataset.period;
        } else if (button.dataset.change) {
            button.parentNode.querySelector("input").stepUp(Number(button.dataset.change));
        }
        refresh(true);
    });
    form.addEventListener("input", () => refresh(true));
    trial.addEventListener("click", (event) => {
        if (!form.reportValidity()) {
            event.preventDefault();
        }
    });
    window.addEventListener("pageshow", () => refresh(false));
    refresh(false);
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setupBlueCatalog, { once: true });
} else {
    setupBlueCatalog();
}
