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

    horizontalSplit = Split([...dashboard.children], {
        ...splitOptions,
        direction: "horizontal"
    });
}

document.getElementById("add-column").onclick = addColumn;

function addColumn() {
    const column = document.createElement("div");
    column.className = "column";

    column.innerHTML = `
        <header> 
            <button class="add dashboard-button">+ Modul</button>
            <button class="remove dashboard-button dashboard-button-remove">×</button>
        </header>
        <div class="modules"></div>
    `;

    dashboard.appendChild(column);
    refreshColumns();

    const container = column.querySelector(".modules");
    let verticalSplit;

    function refreshModules() {
        verticalSplit?.destroy();

        verticalSplit = Split([...container.children], {
            ...splitOptions,
            direction: "vertical"
        });
    }

    column.querySelector(".add").onclick = () => {
        const panel = document.createElement("div");
        panel.className = "module";

        panel.innerHTML = `
            <header>
                <select>
                    <option value="">Vyber modul</option>
                    ${modules
                        .map(
                            (module) =>
                                `<option value="${module.url}">${module.name}</option>`
                        )
                        .join("")}
                </select>
                <button>×</button>
            </header>
            <iframe></iframe>
        `;

        panel.querySelector("select").onchange = (event) => {
            panel.querySelector("iframe").src =
                event.target.value || "about:blank";
        };

        panel.querySelector("button").onclick = () => {
            verticalSplit?.destroy();
            verticalSplit = null;
            panel.remove();
            refreshModules();
        };

        verticalSplit?.destroy();
        verticalSplit = null;
        container.appendChild(panel);
        refreshModules();
    };

    column.querySelector(".remove").onclick = () => {
        verticalSplit?.destroy();
        horizontalSplit?.destroy();
        horizontalSplit = null;
        column.remove();
        refreshColumns();
    };
}

addColumn();
