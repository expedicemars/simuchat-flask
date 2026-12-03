
const telemetry = document.getElementById("telemetry");
const status = document.getElementById("system-status");
const terminal = document.getElementById("terminal-form");
const output = document.getElementById("terminal-output");
const commandInput = document.getElementById("command");
const refreshProgress = document.getElementById("refresh-progress-bar");
const refreshIntervalMs = 5000;

function startRefreshProgress() {
    refreshProgress.style.transition = "none";
    refreshProgress.style.transform = "scaleX(0)";

    requestAnimationFrame(() => {
        refreshProgress.style.transition =
            `transform ${refreshIntervalMs}ms linear`;
        refreshProgress.style.transform = "scaleX(1)";
    });
}

function renderTelemetry(parameters) {
    const elements = parameters.map(parameter => {
        const element = document.createElement("div");

        element.className = "parameter";
        element.classList.toggle("malfunction", parameter.error);

        element.innerHTML = `
            <span class="parameter-label"></span>
            <div class="parameter-reading">
                <span class="parameter-value"></span>
                <span class="parameter-unit"></span>
            </div>
            <span class="parameter-range"></span>
        `;

        element.querySelector(".parameter-label").textContent =
            parameter.label;

        element.querySelector(".parameter-value").textContent =
            parameter.value;

        element.querySelector(".parameter-unit").textContent =
            parameter.unit ?? "";

        element.querySelector(".parameter-range").textContent =
            parameter.range ?? "";

        return element;
    });

    telemetry.replaceChildren(...elements);

    const malfunction = parameters.some(parameter => parameter.error);

    status.textContent = malfunction ? "MALFUNCTION" : "NOMINAL";
    status.classList.toggle("malfunction", malfunction);
}

async function refreshState() {
    try {
        const response = await fetch("/eclss/state", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Unable to load telemetry");
        }

        const data = await response.json();

        renderTelemetry(data.parameters);

    } catch (error) {
        status.textContent = "OFFLINE";
        status.classList.add("malfunction");

    } finally {
        startRefreshProgress();
        setTimeout(refreshState, refreshIntervalMs);
    }
}

terminal.addEventListener("submit", async event => {
    event.preventDefault();

    const command = commandInput.value.trim();
    if (!command) return;

    const button = terminal.querySelector("button");
    button.disabled = true;

    commandInput.value = "";
    output.textContent = "Executing...";

    try {
        const response = await fetch("/eclss/command", {
            method: "POST",
            body: new URLSearchParams({ command })
        });

        const data = await response.json();

        output.textContent = data.message;
        output.classList.toggle(
            "malfunction", !response.ok || !data.success
        );

    } catch (error) {
        output.textContent = "CONNECTION ERROR";
        output.classList.add("malfunction");

    } finally {
        button.disabled = false;
        commandInput.focus();
    }
});

refreshState();
