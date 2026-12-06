const SEED = 2026;
const ASTEROID_CYCLE_DURATION = 100 * 3600;
const DETECTION_RANGE = 1000;

const container = document.getElementById("asteroids");
const status = document.getElementById("status");


// Deterministic random number generator

function seededRandom(seed) {
    return function () {
        seed = (seed + 0x6D2B79F5) | 0;

        let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
        t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;

        return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
}

const random = seededRandom(SEED);

function randomBetween(min, max) {
    return min + random() * (max - min);
}


// Generate the entire asteroid schedule

function generateAsteroids() {
    const asteroids = [];

    let t = 0;
    let id = 1;

    while (t < ASTEROID_CYCLE_DURATION) {
        t += Math.round(randomBetween(10, 20));

        if (t >= ASTEROID_CYCLE_DURATION) break;

        const minDistance = randomBetween(50, 950);
        const duration = randomBetween(40, 90);

        asteroids.push({
            id: id++,
            spawnTime: t,
            minDistance,
            duration,
            energy: randomBetween(5, 25),

            velocity: Math.sqrt(
                DETECTION_RANGE ** 2 - minDistance ** 2
            ) / (duration / 2)
        });
    }

    return asteroids;
}

const asteroids = generateAsteroids();


// Calculate asteroid positions at simulation time t

function getState(t) {
    const timeInCycle =
        ((t % ASTEROID_CYCLE_DURATION) + ASTEROID_CYCLE_DURATION) %
        ASTEROID_CYCLE_DURATION;
    const state = [];

    for (const asteroid of asteroids) {
        const age =
            (timeInCycle - asteroid.spawnTime + ASTEROID_CYCLE_DURATION) %
            ASTEROID_CYCLE_DURATION;
        if (age >= asteroid.duration) continue;

        const distance = Math.hypot(
            asteroid.minDistance,
            asteroid.velocity * (age - asteroid.duration / 2)
        );

        state.push({
            id: asteroid.id,
            distance: Math.round(distance),
            energy: asteroid.energy,
            approaching: age < asteroid.duration / 2
        });
    }

    return state;
}


// Render telemetry

function render(state) {
    status.textContent = `${state.length} OBJECTS`;

    const existing = new Map(
        Array.from(container.children, element => [
            element.dataset.asteroidId,
            element
        ])
    );
    const oldPositions = new Map(
        Array.from(existing, ([id, element]) => [
            id,
            element.getBoundingClientRect().top
        ])
    );
    const nextIds = new Set(state.map(a => String(a.id)));

    for (const [id, element] of existing) {
        if (!nextIds.has(id)) element.remove();
    }

    for (const asteroid of state) {
        const id = String(asteroid.id);
        let element = existing.get(id);

        if (!element) {
            element = createAsteroidElement(asteroid);
            container.append(element);
            element.classList.add("is-entering");
            element.addEventListener("animationend", () => {
                element.classList.remove("is-entering");
            }, { once: true });
        }

        updateAsteroidElement(element, asteroid);
    }

    const moving = [];
    for (const [id, oldTop] of oldPositions) {
        if (!nextIds.has(id)) continue;

        const element = existing.get(id);
        const offset = oldTop - element.getBoundingClientRect().top;
        if (Math.abs(offset) < 1) continue;

        element.classList.add("is-moving");
        element.style.transform = `translateY(${offset}px)`;
        moving.push(element);
    }

    if (moving.length) {
        container.getBoundingClientRect();
        requestAnimationFrame(() => {
            for (const element of moving) {
                element.style.transform = "translateY(0)";
                window.setTimeout(() => {
                    element.classList.remove("is-moving");
                    element.style.transform = "";
                }, 280);
            }
        });
    }
}

function createAsteroidElement(asteroid) {
    const element = document.createElement("article");
    element.className = "asteroid";
    element.dataset.asteroidId = String(asteroid.id);
    element.innerHTML = `
        <div class="asteroid-header">
            <span class="object-id"></span>
            <span class="direction"></span>
        </div>
        <div class="asteroid-data">
            <span class="distance"></span>
            <span class="energy"></span>
        </div>
        <div class="proximity">
            <div class="proximity-fill"></div>
        </div>
    `;
    return element;
}

function updateAsteroidElement(element, asteroid) {
    element.classList.toggle("asteroid--approaching", asteroid.approaching);
    element.classList.toggle("asteroid--receding", !asteroid.approaching);
    element.querySelector(".object-id").textContent =
        `OBJ-${String(asteroid.id).padStart(5, "0")}`;
    element.querySelector(".direction").textContent =
        asteroid.approaching ? "↓ APPROACHING" : "↑ RECEDING";
    element.querySelector(".distance").textContent = `${asteroid.distance} m`;
    element.querySelector(".energy").textContent = `${asteroid.energy.toFixed(2)} MJ`;

    const proximity = Math.max(
        0,
        Math.min(100, 100 - asteroid.distance / DETECTION_RANGE * 100)
    );
    element.querySelector(".proximity-fill").style.width = `${proximity}%`;
}


// Simulation clock

const data = await fetch("/dashboard/simulation-time").then(r => r.json());

const startTime = new Date(data.start_time);
const elapsedAtLoad = new Date(data.server_time) - startTime;
const clockStartedAt = performance.now();

function getSimulationTime() {
    return Math.floor(
        (elapsedAtLoad + performance.now() - clockStartedAt) / 1000
    );
}


// Refresh

function refresh() {
    render(getState(getSimulationTime()));
}

refresh();
setInterval(refresh, 1000);