const panelButtons = [
    ...document.querySelectorAll("[data-admin-panel-button]")
];
const panels = [...document.querySelectorAll("[data-admin-panel]")];
const activePanelStorageKey = "emmc-admin-active-panel";

function showPanel(panelName) {
    panels.forEach(panel => {
        panel.hidden = panel.dataset.adminPanel !== panelName;
    });

    panelButtons.forEach(button => {
        button.setAttribute(
            "aria-pressed",
            String(button.dataset.adminPanelButton === panelName)
        );
    });

    sessionStorage.setItem(activePanelStorageKey, panelName);
}

panelButtons.forEach(button => {
    button.addEventListener("click", () => {
        showPanel(button.dataset.adminPanelButton);
    });
});

const savedPanel = sessionStorage.getItem(activePanelStorageKey);
if (panels.some(panel => panel.dataset.adminPanel === savedPanel)) {
    showPanel(savedPanel);
}

const dashboardStatusButton = document.getElementById("request-dashboard-status");
const dashboardStatusMessage = document.getElementById("dashboard-status-message");
const dashboardStatusResults = document.getElementById("dashboard-status-results");

dashboardStatusButton.addEventListener("click", async () => {
    dashboardStatusButton.disabled = true;
    dashboardStatusMessage.textContent = "Zjišťuji stav připojených dashboardů…";
    dashboardStatusResults.replaceChildren();

    try {
        const response = await fetch("/admin/dashboard-status", { method: "POST" });
        if (!response.ok) {
            throw new Error(`Požadavek selhal (${response.status}).`);
        }

        const result = await response.json();
        if (!Array.isArray(result.sessions)) {
            throw new Error("Server vrátil neplatnou odpověď.");
        }

        if (result.sessions.length === 0) {
            dashboardStatusMessage.textContent = "Nejsou připojené žádné dashboardy.";
            return;
        }

        dashboardStatusMessage.textContent = "Výsledek posledního dotazu:";
        for (const session of result.sessions) {
            const item = document.createElement("li");
            const modules = session.responded
                ? (session.modules.length ? session.modules.join(", ") : "Žádné moduly")
                : "Neodpověděl";
            item.textContent = `${session.session}: ${modules}`;
            dashboardStatusResults.appendChild(item);
        }
    } catch (error) {
        dashboardStatusMessage.textContent = `Nepodařilo se zjistit stav: ${error.message}`;
    } finally {
        dashboardStatusButton.disabled = false;
    }
});
