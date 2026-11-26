let modules = await fetch("/modules").then((response) => response.json());

const dashboard = document.getElementById("dashboard");
let horizontalSplit;

const splitOptions = {
    gutterSize: 5,
    minSize: 50,
    onDragStart: () => document.body.classList.add("resizing"),
    onDragEnd: () => document.body.classList.remove("resizing")
};

function refreshColumns() {
    horizontalSplit?.destroy();

    const columns = [...dashboard.querySelectorAll(":scope > .column")];
    if (columns.length === 0) {
        horizontalSplit = null;
        return;
    }

    horizontalSplit = Split(columns, {
        ...splitOptions,
        direction: "horizontal"
    });
}

function updateEmptyState(container, itemSelector, stateClass, text) {
    const hasItems = container.querySelector(itemSelector);
    const state = container.querySelector(`:scope > .${stateClass}`);

    if (hasItems) {
        state?.remove();
    } else if (!state) {
        const emptyState = document.createElement("div");
        emptyState.className = `empty-state ${stateClass}`;
        emptyState.textContent = text;
        container.appendChild(emptyState);
    }
}

document.getElementById("add-column").onclick = addColumn;

function addColumn() {
    const column = document.createElement("div");
    column.className = "column";

    column.innerHTML = `
        <header class="column-header">  
            <button class="add dashboard-button">+ Modul</button>
            <button class="remove dashboard-button dashboard-button-remove">Odebrat sloupec</button>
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
        "Není tu žádný sloupec. Přidej ho tlačítkem v hlavičce. Do sloupců můžeš přidávat jednotlivé moduly."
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

    column.querySelector(".add").onclick = () => {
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
                <button class="dashboard-button dashboard-button-remove">Odebrat modul</button>
            </header>
            <div class="empty-state module-empty-state">Vyber modul výše.</div>
            <iframe hidden></iframe>
        `;

        panel.querySelector("select").onchange = (event) => {
            const iframe = panel.querySelector("iframe");
            const emptyState = panel.querySelector(".module-empty-state");
            iframe.src = event.target.value || "about:blank";
            iframe.hidden = !event.target.value;
            emptyState.hidden = Boolean(event.target.value);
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
    };

    column.querySelector(".remove").onclick = () => {
        verticalSplit?.destroy();
        horizontalSplit?.destroy();
        horizontalSplit = null;
        column.remove();
        updateEmptyState(
            dashboard,
            ":scope > .column",
            "dashboard-empty-state",
            "Není tu žádný sloupec. Přidej ho tlačítkem v hlavičce. Do sloupců můžeš přidávat jednotlivé moduly."
        );
        refreshColumns();
    };
}

updateEmptyState(
    dashboard,
    ":scope > .column",
    "dashboard-empty-state",
    "Není tu žádný sloupec. Přidej ho tlačítkem v hlavičce. Do sloupců můžeš přidávat jednotlivé moduly."
);
