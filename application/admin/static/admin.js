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
