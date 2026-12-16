function setupBlueCatalog() {
    const form = document.querySelector("#bc-order");
    if (!form) {
        return;
    }
    const { plan, period, users, warehouses, extra, pricelist_id: pricelist } = form.elements;
    const cards = [...form.querySelectorAll("[data-plan]")];
    const terms = [...form.querySelectorAll("[data-period]")];
    const trial = form.querySelector("#bc-trial");
    const trialUrl = new URL(trial.href);
    const format = new Intl.NumberFormat(document.documentElement.lang.replace("_", "-") || "en");
    const display = (price) => form.dataset.currency + " " + format.format(price);

    function refresh(save) {
        const dts = plan.value === "dts";
        if (dts) {
            period.value = "month";
        }
        const card = cards.find((item) => item.dataset.plan === plan.value);
        for (const item of cards) {
            item.setAttribute("aria-pressed", item === card);
        }
        for (const button of terms) {
            const active = button.dataset.period === period.value;
            button.classList.toggle("active", active);
            button.setAttribute("aria-pressed", active);
        }
        form.querySelector("#bc-name").textContent = card.querySelector("strong").textContent;
        for (const part of form.querySelectorAll("[data-part]")) {
            part.hidden = ![plan.value, dts ? "dts" : "saas"].includes(part.dataset.part);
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
        const count = dts ? Number(warehouses.value) : 1;
        const seats = Number(dts ? extra.value : users.value);
        const valid = dts ? warehouses.validity.valid && extra.validity.valid : users.validity.valid;
        form.querySelector("#bc-base").textContent = valid ? display(base) + (dts ? " × " + count : "") : "—";
        form.querySelector("#bc-seats").textContent = valid ? display(rate) + " × " + seats : "—";
        form.querySelector("#bc-price").textContent = valid ? display(base * count + rate * seats) : "—";
        trialUrl.search = new URLSearchParams({
            saas_template_id: trial.dataset.package,
            period: period.value,
            max_users_limit: users.value,
            pricelist_id: pricelist.value,
        });
        trial.href = trialUrl.href;
        if (save && valid) {
            const url = new URL(location.href);
            for (const field of [plan, period, users, warehouses, extra]) {
                if (field.disabled) {
                    url.searchParams.delete(field.name);
                } else {
                    url.searchParams.set(field.name, field.value);
                }
            }
            history.replaceState(history.state, "", url);
        }
    }
    form.addEventListener("click", (event) => {
        const button = event.target.closest("button[type=button]");
        if (!button) {
            return;
        }
        if (button.dataset.plan) {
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
