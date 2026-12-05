let modules = await fetch("/modules").then((response) => response.json());

const dashboard = document.getElementById("dashboard");
const simulationTime = document.getElementById("dashboard-simulation-time");
const alarmAnnouncement = document.getElementById("alarm-announcement");
let horizontalSplit;
let currentAlarmState = { active: false, message: "" };
const emptyDashboardMessage =
    "Není tu žádný sloupec. Přidej ho tlačítkem v hlavičce. Do sloupců můžeš přidávat jednotlivé moduly.";
const chatModule = modules.find((module) => module.name === "M2 Chat");
const dashboardSocket = io("/dashboard");
let receivedAlarmUpdate = false;

if (!chatModule) {
    throw new Error("Chat module is missing from the /modules response.");
}

const simulationTimeResponse = await fetch("/dashboard/simulation-time");
if (!simulationTimeResponse.ok) {
    throw new Error(`Unable to load simulation time: ${simulationTimeResponse.status}`);
}
const simulationTimeData = await simulationTimeResponse.json();
const simulationStartTime = new Date(simulationTimeData.start_time);
const elapsedAtLoad = new Date(simulationTimeData.server_time) - simulationStartTime;
const clockStartedAt = performance.now();

function updateSimulationTime() {
    let elapsedSeconds = Math.floor((elapsedAtLoad + performance.now() - clockStartedAt) / 1000);
    const sign = elapsedSeconds < 0 ? "- " : "";
    elapsedSeconds = Math.abs(elapsedSeconds);
    const hours = Math.floor(elapsedSeconds / 3600);
    const minutes = Math.floor((elapsedSeconds % 3600) / 60);
    const seconds = elapsedSeconds % 60;
    simulationTime.textContent = sign
        + String(hours).padStart(2, "0") + " : "
        + String(minutes).padStart(2, "0") + " : "
        + String(seconds).padStart(2, "0");
}

updateSimulationTime();
setInterval(updateSimulationTime, 1000);

const splitOptions = {
    gutterSize: 5,
    minSize: 50,
    onDragStart: () => document.body.classList.add("resizing"),
    onDragEnd: () => document.body.classList.remove("resizing")
};

function refreshColumns() {
    horizontalSplit?.destroy();

    const columns = [
        ...dashboard.querySelectorAll(":scope > .column:not([hidden])")
    ];
    if (!alarmAnnouncement.hidden && columns.length > 0) {
        columns.push(alarmAnnouncement);
    }

    if (columns.length === 0) {
        horizontalSplit = null;
        return;
    }

    horizontalSplit = Split(columns, {
        ...splitOptions,
        direction: "horizontal"
    });
}

function applyAlarmState(state) {
    if (typeof state?.active !== "boolean" || typeof state.message !== "string") {
        console.error("Received an invalid dashboard alarm state.");
        return;
    }

    currentAlarmState = state;
    document.body.classList.toggle("alarm-active", state.active);
    alarmAnnouncement.hidden = !state.active;
    alarmAnnouncement.textContent = state.message;
    document.getElementById("add-column").disabled = state.active;

    for (const column of dashboard.querySelectorAll(":scope > .column")) {
        const modulesInColumn = [...column.querySelectorAll(":scope .module")];
        const hasChat = modulesInColumn.some(
            (panel) => panel.querySelector(".module-select")?.value === chatModule.url
        );

        for (const panel of modulesInColumn) {
            const select = panel.querySelector(".module-select");
            const iframe = panel.querySelector("iframe");
            const emptyState = panel.querySelector(".module-empty-state");
            const isChat = select.value === chatModule.url;
            panel.hidden = state.active && !isChat;
            select.disabled = state.active;
            panel.querySelector(".module-header button").disabled = state.active;
            iframe.hidden = !select.value || (state.active && !isChat);
            emptyState.hidden = Boolean(select.value) || (state.active && !isChat);
        }

        column.hidden = state.active && !hasChat;
        column.querySelector(".add").disabled = state.active;
        column.querySelector(".remove").disabled = state.active;
    }

    refreshColumns();
}

dashboardSocket.on("alarm_state", (state) => {
    receivedAlarmUpdate = true;
    applyAlarmState(state);
});

dashboardSocket.on("dashboard_status_request", (_request, acknowledge) => {
    if (typeof acknowledge !== "function") {
        return;
    }

    const openModules = [
        ...dashboard.querySelectorAll(".module:not([hidden]) .module-select")
    ]
        .map((select) => modules.find((module) => module.url === select.value)?.name)
        .filter((name) => typeof name === "string");

    if (document.body.classList.contains("alarm-active")) {
        openModules.push("Sdělení poplachu");
    }

    acknowledge({ modules: openModules });
});

const alarmResponse = await fetch("/dashboard/alarm");
if (!alarmResponse.ok) {
    throw new Error(`Unable to load alarm state: ${alarmResponse.status}`);
}
const initialAlarmState = await alarmResponse.json();
if (!receivedAlarmUpdate) {
    applyAlarmState(initialAlarmState);
}

function updateEmptyState(container, itemSelector, stateClass, text, onAction) {
    const hasItems = container.querySelector(itemSelector);
    const state = container.querySelector(`:scope > .${stateClass}`);

    if (hasItems) {
        state?.remove();
    } else if (!state) {
        const emptyState = document.createElement("div");
        emptyState.className = `empty-state ${stateClass}`;
        const message = document.createElement("span");
        message.textContent = text;
        emptyState.appendChild(message);

        if (onAction) {
            const action = document.createElement("button");
            action.type = "button";
            action.className = "dashboard-button dashboard-chat-shortcut";
            action.textContent = "→ zkratka na Chat";
            action.title = "Vytvořit sloupec s chatem";
            action.onclick = onAction;
            emptyState.appendChild(action);
        }

        container.appendChild(emptyState);
    }
}

document.getElementById("add-column").onclick = () => addColumn();

const toggleHeadersButton = document.getElementById("toggle-headers");
toggleHeadersButton.onclick = () => {
    const headersHidden = document.body.classList.toggle("panel-headers-hidden");
    toggleHeadersButton.textContent = headersHidden
        ? "Zobrazit hlavičky"
        : "Skrýt hlavičky";
    toggleHeadersButton.setAttribute("aria-pressed", String(headersHidden));
};

function addColumn(selectedModule = null) {
    const column = document.createElement("div");
    column.className = "column";

    column.innerHTML = `
        <header class="column-header">  
            <button class="add dashboard-button">+ Modul</button>
            <button class="remove dashboard-button dashboard-button-remove">- Sloupec</button>
        </header>
        <div class="modules">
            <div class="empty-state modules-empty-state">Není tu žádný modul. Přidej ho tlačítkem v hlavičce.</div>
        </div>
    `;

    dashboard.appendChild(column);
    updateEmptyState(
        dashboard,
        ":scope > .column",
        "dashboard-empty-state",
        emptyDashboardMessage
    );
    refreshColumns();

    const container = column.querySelector(".modules");
    let verticalSplit;

    function refreshModules() {
        verticalSplit?.destroy();

        const panels = [...container.querySelectorAll(":scope > .module")];
        if (panels.length === 0) {
            verticalSplit = null;
            return;
        }

        verticalSplit = Split(panels, {
            ...splitOptions,
            direction: "vertical"
        });
    }

    function addModule(moduleToSelect = null) {
        const panel = document.createElement("div");
        panel.className = "module";

        panel.innerHTML = `
            <header class="module-header">
                <select class="module-select">
                    <option value="">Vyber modul</option>
                    ${modules
                        .map(
                            (module) =>
                                `<option value="${module.url}">${module.name}</option>`
                        )
                        .join("")}
                </select>
                <button class="dashboard-button dashboard-button-remove">- Modul</button>
            </header>
            <div class="empty-state module-empty-state">Vyber modul výše.</div>
            <iframe hidden scrolling="auto"></iframe>
        `;

        const select = panel.querySelector("select");
        const iframe = panel.querySelector("iframe");
        const emptyState = panel.querySelector(".module-empty-state");
        select.onchange = () => {
            iframe.src = select.value || "about:blank";
            iframe.hidden = !select.value;
            emptyState.hidden = Boolean(select.value);
            applyAlarmState(currentAlarmState);
        };

        panel.querySelector("button").onclick = () => {
            verticalSplit?.destroy();
            verticalSplit = null;
            panel.remove();
            updateEmptyState(
                container,
                ":scope > .module",
                "modules-empty-state",
                "Není tu žádný modul. Přidej ho tlačítkem v hlavičce."
            );
            refreshModules();
        };

        verticalSplit?.destroy();
        verticalSplit = null;
        container.appendChild(panel);
        updateEmptyState(
            container,
            ":scope > .module",
            "modules-empty-state",
            "Není tu žádný modul. Přidej ho tlačítkem v hlavičce."
        );
        refreshModules();

        if (moduleToSelect) {
            select.value = moduleToSelect.url;
            select.onchange();
        }
        applyAlarmState(currentAlarmState);
    }

    column.querySelector(".add").onclick = () => addModule();

    column.querySelector(".remove").onclick = () => {
        verticalSplit?.destroy();
        horizontalSplit?.destroy();
        horizontalSplit = null;
        column.remove();
        updateEmptyState(
            dashboard,
            ":scope > .column",
            "dashboard-empty-state",
            emptyDashboardMessage,
            () => addColumn(chatModule)
        );
        refreshColumns();
    };

    if (selectedModule) {
        addModule(selectedModule);
    }
}

function addChatColumn() {
    addColumn(chatModule);
}

updateEmptyState(
    dashboard,
    ":scope > .column",
    "dashboard-empty-state",
    emptyDashboardMessage,
    addChatColumn
);
applyAlarmState(currentAlarmState);
