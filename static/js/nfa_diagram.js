function drawNFADiagram(states, transitions, startState, acceptedStates, currentStates, svgId = "nfa-svg") {
    const diagramBox = document.getElementById(svgId);
    const circleRadius = 26;

    const positionOf = {};
    states.forEach((state, index) => {
        const angle = (2 * Math.PI * index) / states.length;
        positionOf[state] = {
            x: 380 + 220 * Math.cos(angle),
            y: 170 + 100 * Math.sin(angle),
        };
    });

    const arrows = {};
    for (const fromState in transitions) {
        for (const symbol in transitions[fromState]) {
            let toStates = transitions[fromState][symbol];
            if (typeof toStates === "string") toStates = [toStates];

            for (const toState of toStates) {
                if (!positionOf[fromState] || !positionOf[toState]) continue;
                const arrowName = fromState + "->" + toState;
                if (!arrows[arrowName]) {
                    arrows[arrowName] = { fromState: fromState, toState: toState, symbols: [] };
                }
                arrows[arrowName].symbols.push(symbol);
            }
        }
    }

    let drawing = `<defs><marker id="${svgId}-arrowhead" viewBox="0 0 10 10" refX="9" refY="5"
        markerWidth="7" markerHeight="7" orient="auto">
        <polygon points="0 1, 10 5, 0 9" fill="#94a3b8"/></marker></defs>`;

    for (const arrowName in arrows) {
        const from = positionOf[arrows[arrowName].fromState];
        const to = positionOf[arrows[arrowName].toState];
        const labelText = arrows[arrowName].symbols.join(", ");

        if (from === to) {
            const top = from.y - circleRadius;
            drawing += `<path class="edge-path" marker-end="url(#${svgId}-arrowhead)"
                d="M ${from.x - 10} ${top} C ${from.x - 25} ${top - 40}, ${from.x + 25} ${top - 40}, ${from.x + 10} ${top}"/>`;
            drawing += `<text class="edge-label" x="${from.x}" y="${top - 38}">${labelText}</text>`;
        } else {
            const distance = Math.hypot(to.x - from.x, to.y - from.y);
            const stepX = (to.x - from.x) / distance;
            const stepY = (to.y - from.y) / distance;

            const startX = from.x + stepX * circleRadius;
            const startY = from.y + stepY * circleRadius;
            const endX = to.x - stepX * (circleRadius + 3);
            const endY = to.y - stepY * (circleRadius + 3);

            const curveX = (startX + endX) / 2 - stepY * 30;
            const curveY = (startY + endY) / 2 + stepX * 30;

            drawing += `<path class="edge-path" marker-end="url(#${svgId}-arrowhead)"
                d="M ${startX} ${startY} Q ${curveX} ${curveY} ${endX} ${endY}"/>`;
            drawing += `<text class="edge-label" x="${curveX}" y="${curveY}">${labelText}</text>`;
        }
    }

    if (positionOf[startState]) {
        const start = positionOf[startState];
        drawing += `<line class="edge-path" marker-end="url(#${svgId}-arrowhead)"
            x1="${start.x - circleRadius - 36}" y1="${start.y}"
            x2="${start.x - circleRadius - 3}" y2="${start.y}"/>`;
    }

    for (const state of states) {
        const position = positionOf[state];
        const isAccepting = acceptedStates.has(state);
        const isCurrent = currentStates.has(state);

        let circleStyle = "state-circle";
        if (isAccepting) circleStyle += " accepting";
        if (isCurrent) circleStyle += " active";

        drawing += `<circle class="${circleStyle}" cx="${position.x}" cy="${position.y}" r="${circleRadius}"/>`;

        if (isAccepting) {
            drawing += `<circle cx="${position.x}" cy="${position.y}" r="${circleRadius - 5}"
                fill="none" stroke="#34d399" stroke-width="1.8"/>`;
        }

        drawing += `<text class="state-label" x="${position.x}" y="${position.y}">${state}</text>`;
    }

    diagramBox.innerHTML = drawing;
}