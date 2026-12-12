document.getElementById("dfaForm").addEventListener("submit", async function (event) {
    event.preventDefault();

    try {
        const data = {
            states: document.getElementById("states").value.split(",").map(x => x.trim()).filter(Boolean),
            alphabet: document.getElementById("alphabet").value.split(",").map(x => x.trim()).filter(Boolean),
            transition: JSON.parse(document.getElementById("transition").value),
            start_state: document.getElementById("start_state").value.trim(),
            accepted_states: document.getElementById("accepted_states").value.split(",").map(x => x.trim()).filter(Boolean),
            test_string: document.getElementById("test_string").value
        };

        const response = await fetch("/api/dfa/check", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        document.getElementById("result").textContent = result.message;
        document.getElementById("result").style.color =
            result.success && result.accepted ? "green" : "red";

        const finalState = result.current_state || result.final_state || null;
        renderDFAFromInputs(finalState);
    } catch (error) {
        document.getElementById("result").textContent = "Error: " + error.message;
        document.getElementById("result").style.color = "red";
    }
});

function drawDFADiagram(states, transitions, startState, acceptedSet, activeState = null) {
    const svg = document.getElementById("dfa-svg");
    if (!svg || !Array.isArray(states) || states.length === 0) return;

    const SVG_NS = "http://www.w3.org/2000/svg";
    const width = 760;
    const height = 340;
    const cx = width / 2;
    const cy = height / 2 + 8;
    const radiusX = Math.min(240, Math.max(110, states.length * 45));
    const radiusY = Math.min(105, Math.max(70, states.length * 22));
    const nodeRadius = 26;

    svg.innerHTML = "";

    const defs = document.createElementNS(SVG_NS, "defs");
    const marker = document.createElementNS(SVG_NS, "marker");
    marker.setAttribute("id", "arrow");
    marker.setAttribute("viewBox", "0 0 10 10");
    marker.setAttribute("refX", "9");
    marker.setAttribute("refY", "5");
    marker.setAttribute("markerWidth", "7");
    marker.setAttribute("markerHeight", "7");
    marker.setAttribute("orient", "auto-start-reverse");

    const arrowPoly = document.createElementNS(SVG_NS, "polygon");
    arrowPoly.setAttribute("points", "0 1, 10 5, 0 9");
    arrowPoly.setAttribute("fill", "#94a3b8");
    marker.appendChild(arrowPoly);
    defs.appendChild(marker);
    svg.appendChild(defs);

    const positions = {};
    states.forEach((state, i) => {
        const angle = (2 * Math.PI * i) / states.length - Math.PI / 2;
        positions[state] = {
            x: cx + (states.length === 1 ? 0 : radiusX * Math.cos(angle)),
            y: cy + (states.length === 1 ? 0 : radiusY * Math.sin(angle)),
        };
    });

    const groupedEdges = {};
    Object.entries(transitions || {}).forEach(([fromState, symbolMap]) => {
        if (!positions[fromState] || !symbolMap || typeof symbolMap !== "object") return;
        Object.entries(symbolMap).forEach(([symbol, toState]) => {
            if (!positions[toState]) return;
            const key = `${fromState}|||${toState}`;
            if (!groupedEdges[key]) {
                groupedEdges[key] = { from: fromState, to: toState, symbols: [] };
            }
            groupedEdges[key].symbols.push(symbol);
        });
    });

    Object.values(groupedEdges).forEach(({ from, to, symbols }) => {
        const labelText = symbols.join(", ");
        const p1 = positions[from];
        const p2 = positions[to];

        if (from === to) {
            const loopW = 24;
            const loopH = 38;
            const startX = p1.x - 10;
            const startY = p1.y - nodeRadius + 2;
            const endX = p1.x + 10;
            const endY = p1.y - nodeRadius + 2;

            const d = `M ${startX} ${startY} C ${p1.x - loopW} ${p1.y - nodeRadius - loopH}, ${p1.x + loopW} ${p1.y - nodeRadius - loopH}, ${endX} ${endY}`;
            const path = document.createElementNS(SVG_NS, "path");
            path.setAttribute("d", d);
            path.setAttribute("class", "edge-path");
            path.setAttribute("marker-end", "url(#arrow)");
            svg.appendChild(path);

            const text = document.createElementNS(SVG_NS, "text");
            text.setAttribute("x", p1.x);
            text.setAttribute("y", p1.y - nodeRadius - loopH - 4);
            text.setAttribute("class", "edge-label");
            text.textContent = labelText;
            svg.appendChild(text);
        } else {
            const dx = p2.x - p1.x;
            const dy = p2.y - p1.y;
            const dist = Math.hypot(dx, dy) || 1;
            const nx = -dy / dist;
            const ny = dx / dist;
            const curveOffset = 28;

            const midX = (p1.x + p2.x) / 2 + nx * curveOffset;
            const midY = (p1.y + p2.y) / 2 + ny * curveOffset;

            const startAngle = Math.atan2(midY - p1.y, midX - p1.x);
            const endAngle = Math.atan2(midY - p2.y, midX - p2.x);
            const sx = p1.x + nodeRadius * Math.cos(startAngle);
            const sy = p1.y + nodeRadius * Math.sin(startAngle);
            const ex = p2.x + (nodeRadius + 4) * Math.cos(endAngle);
            const ey = p2.y + (nodeRadius + 4) * Math.sin(endAngle);

            const path = document.createElementNS(SVG_NS, "path");
            path.setAttribute("d", `M ${sx} ${sy} Q ${midX} ${midY} ${ex} ${ey}`);
            path.setAttribute("class", "edge-path");
            path.setAttribute("marker-end", "url(#arrow)");
            svg.appendChild(path);

            const text = document.createElementNS(SVG_NS, "text");
            text.setAttribute("x", midX + nx * 12);
            text.setAttribute("y", midY + ny * 12);
            text.setAttribute("class", "edge-label");
            text.textContent = labelText;
            svg.appendChild(text);
        }
    });

    if (startState && positions[startState]) {
        const sp = positions[startState];
        const startLine = document.createElementNS(SVG_NS, "line");
        startLine.setAttribute("x1", sp.x - nodeRadius - 36);
        startLine.setAttribute("y1", sp.y);
        startLine.setAttribute("x2", sp.x - nodeRadius - 3);
        startLine.setAttribute("y2", sp.y);
        startLine.setAttribute("class", "edge-path");
        startLine.setAttribute("marker-end", "url(#arrow)");
        svg.appendChild(startLine);
    }

    states.forEach((state) => {
        const pos = positions[state];
        const isAccepting = acceptedSet.has(state);
        const isActive = activeState === state;

        const circle = document.createElementNS(SVG_NS, "circle");
        circle.setAttribute("cx", pos.x);
        circle.setAttribute("cy", pos.y);
        circle.setAttribute("r", nodeRadius);
        circle.setAttribute(
            "class",
            `state-circle${isAccepting ? " accepting" : ""}${isActive ? " active" : ""}`
        );
        svg.appendChild(circle);

        if (isAccepting) {
            const innerRing = document.createElementNS(SVG_NS, "circle");
            innerRing.setAttribute("cx", pos.x);
            innerRing.setAttribute("cy", pos.y);
            innerRing.setAttribute("r", nodeRadius - 5);
            innerRing.setAttribute("fill", "none");
            innerRing.setAttribute("stroke", isActive ? "#f8fafc" : "#34d399");
            innerRing.setAttribute("stroke-width", "1.8");
            svg.appendChild(innerRing);
        }

        const label = document.createElementNS(SVG_NS, "text");
        label.setAttribute("x", pos.x);
        label.setAttribute("y", pos.y);
        label.setAttribute("class", "state-label");
        label.textContent = state;
        svg.appendChild(label);
    });
}

function renderDFAFromInputs(finalState = null) {
    const statesInput = document.getElementById("states")?.value || "";
    const transitionsRaw = document.getElementById("transition")?.value || "{}";
    const startState = (document.getElementById("start_state")?.value || "").trim();
    const acceptedRaw = document.getElementById("accepted_states")?.value || "";

    const states = statesInput.split(",").map(s => s.trim()).filter(Boolean);
    const acceptedSet = new Set(acceptedRaw.split(",").map(s => s.trim()).filter(Boolean));

    let transitions = {};
    try {
        transitions = JSON.parse(transitionsRaw);
    } catch {
        return;
    }

    drawDFADiagram(states, transitions, startState, acceptedSet, finalState);
}
const nfaFormEl = document.getElementById("nfaForm");
if (nfaFormEl) {
    nfaFormEl.addEventListener("submit", async function (event) {
        event.preventDefault();

        try {
            const data = {
                states: document.getElementById("nfa_states").value.split(",").map(x => x.trim()).filter(Boolean),
                alphabet: document.getElementById("nfa_alphabet").value.split(",").map(x => x.trim()).filter(Boolean),
                transition: JSON.parse(document.getElementById("nfa_transition").value),
                start_state: document.getElementById("nfa_start_state").value.trim(),
                accepted_states: document.getElementById("nfa_accepted_states").value.split(",").map(x => x.trim()).filter(Boolean),
                test_string: document.getElementById("nfa_test_string").value
            };

            const response = await fetch("/api/nfa/check", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            const resultEl = document.getElementById("nfa-result");

            resultEl.textContent = result.message;
            resultEl.style.color =
                result.success && result.accepted ? "green" : "red";

            const activeStates = result.current_states || result.final_states || result.active_states || [];
            renderNFAFromInputs(activeStates);
        } catch (error) {
            document.getElementById("nfa-result").textContent = "Error: " + error.message;
            document.getElementById("nfa-result").style.color = "red";
        }
    });
}

function renderNFAFromInputs(activeStateList = []) {
    if (!document.getElementById("nfa-svg")) return;

    const statesInput = document.getElementById("nfa_states")?.value || "";
    const transitionsRaw = document.getElementById("nfa_transition")?.value || "{}";
    const startState = (document.getElementById("nfa_start_state")?.value || "").trim();
    const acceptedRaw = document.getElementById("nfa_accepted_states")?.value || "";

    const states = statesInput.split(",").map(s => s.trim()).filter(Boolean);
    const acceptedSet = new Set(acceptedRaw.split(",").map(s => s.trim()).filter(Boolean));
    const activeSet = new Set(Array.isArray(activeStateList) ? activeStateList : [activeStateList].filter(Boolean));

    let transitions = {};
    try {
        transitions = JSON.parse(transitionsRaw);
    } catch {
        return;
    }

    drawNFADiagram(states, transitions, startState, acceptedSet, activeSet);
}

document.addEventListener("DOMContentLoaded", () => {
    renderNFAFromInputs();
    ["nfa_states", "nfa_transition", "nfa_start_state", "nfa_accepted_states"].forEach((id) => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener("input", () => renderNFAFromInputs());
        }
    });
});

document.addEventListener("DOMContentLoaded", () => {
    renderDFAFromInputs();
    ["states", "transition", "start_state", "accepted_states"].forEach((id) => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener("input", () => renderDFAFromInputs());
        }
    });
});

function readOpsAutomaton(prefix) {
    return {
        states: document.getElementById(prefix + "states").value.split(",").map(x => x.trim()).filter(Boolean),
        alphabet: document.getElementById(prefix + "alphabet").value.split(",").map(x => x.trim()).filter(Boolean),
        transition: JSON.parse(document.getElementById(prefix + "transition").value),
        start_state: document.getElementById(prefix + "start_state").value.trim(),
        accepted_states: document.getElementById(prefix + "accepted_states").value.split(",").map(x => x.trim()).filter(Boolean)
    };
}

function updateOpsFields() {
    const operation = document.getElementById("ops_operation").value;
    const needsB = operation === "union" || operation === "intersection" || operation === "concatenation";
    document.getElementById("ops_b_fields").style.display = needsB ? "block" : "none";
}

const opsFormEl = document.getElementById("opsForm");
if (opsFormEl) {
    document.getElementById("ops_operation").addEventListener("change", updateOpsFields);
    updateOpsFields();

    opsFormEl.addEventListener("submit", async function (event) {
        event.preventDefault();

        const resultEl = document.getElementById("ops-result");

        try {
            const operation = document.getElementById("ops_operation").value;

            const data = {
                operation: operation,
                automaton1: readOpsAutomaton("ops_a_"),
                test_string: document.getElementById("ops_test_string").value
            };

            if (operation === "union" || operation === "intersection" || operation === "concatenation") {
                data.automaton2 = readOpsAutomaton("ops_b_");
            }

            const response = await fetch("/api/operations/run", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            resultEl.textContent = result.message;
            resultEl.style.color =
                result.success && result.accepted ? "green" : "red";

            if (result.success) {
                const automaton = result.automaton;
                drawNFADiagram(
                    automaton.states,
                    automaton.transition,
                    automaton.start_state,
                    new Set(automaton.accepted_states),
                    new Set(result.current_states),
                    "ops-svg"
                );
            }
        } catch (error) {
            resultEl.textContent = "Error: " + error.message;
            resultEl.style.color = "red";
        }
    });
 
 // --- REGEX LOGIC ---
const regexFormEl = document.getElementById("regexForm");
if (regexFormEl) {
    regexFormEl.addEventListener("submit", async function (event) {
        event.preventDefault();

        try {
            const data = {
                regex: document.getElementById("regex_input").value.trim(),
                test_string: document.getElementById("regex_test_string").value
            };

            const response = await fetch("/api/regex/check", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            const resultEl = document.getElementById("regex-result");

            resultEl.textContent = result.message;
            resultEl.style.color = result.success && result.accepted ? "green" : "red";

            if (result.success && result.automaton) {
                const transDict = {};
                result.automaton.transition.forEach(t => {
                    if (!transDict[t.from]) transDict[t.from] = {};
                    if (!transDict[t.from][t.label]) transDict[t.from][t.label] = [];
                    transDict[t.from][t.label].push(t.to);
                });
                // Re-using the NFA drawing function from your file
                drawNFADiagram(
                    result.automaton.states,
                    transDict,
                    result.automaton.start_state,
                    new Set(result.automaton.accepted_states),
                    new Set(), 
                    "regex-svg"
                );
            }
        } catch (error) {
            document.getElementById("regex-result").textContent = "Error: " + error.message;
            document.getElementById("regex-result").style.color = "red";
        }
    });
}   
}