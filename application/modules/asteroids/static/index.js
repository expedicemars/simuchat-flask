const SEED = 2026;
const SIMULATION_DURATION = 100 * 3600;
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

    while (t < SIMULATION_DURATION) {
        t += Math.round(randomBetween(10, 20));

        if (t >= SIMULATION_DURATION) break;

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
    return asteroids
        .filter(a =>
            t >= a.spawnTime &&
            t < a.spawnTime + a.duration
        )
        .map(a => {
            const age = t - a.spawnTime;

            const distance = Math.hypot(
                a.minDistance,
                a.velocity * (age - a.duration / 2)
            );

            return {
                id: a.id,
                distance: Math.round(distance),
                energy: a.energy,
                approaching: age < a.duration / 2
            };
        })
        .sort((a, b) => a.distance - b.distance);
}


// Render telemetry

function render(state) {
    status.textContent = `${state.length} OBJECTS`;

    container.innerHTML = state.map(a => `
        <div class="asteroid">
            <div class="asteroid-header">
                <span>OBJ-${String(a.id).padStart(5, "0")}</span>
                <span>
                    ${a.approaching ? "↓ APPROACHING" : "↑ RECEDING"}
                </span>
            </div>

            <div class="asteroid-data">
                <span class="distance">${a.distance} m</span>
                <span class="energy">${a.energy.toFixed(2)} MJ</span>
            </div>

            <div class="proximity">
                <div class="proximity-fill"
                     style="width: ${100 - a.distance / DETECTION_RANGE * 100}%">
                </div>
            </div>
        </div>
    `).join("");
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