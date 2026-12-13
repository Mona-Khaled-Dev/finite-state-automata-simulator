function drawRegexDiagram(states, transitions, startState, acceptedStates, currentStates, svgId) {
    const diagramBox = document.getElementById(svgId);
    if (!diagramBox) return;

    let cyContainer = document.getElementById("regex-cy-container");
    if (!cyContainer) {
        cyContainer = document.createElement("div");
        cyContainer.id = "regex-cy-container";
        
        cyContainer.style.width = "100%";
        cyContainer.style.height = "500px";
        cyContainer.style.display = "flex";
        cyContainer.style.justifyContent = "center";
        cyContainer.style.alignItems = "center";
        cyContainer.style.backgroundColor = "#111827";
        cyContainer.style.borderRadius = "8px";
        
        diagramBox.style.display = "none";
        diagramBox.parentNode.insertBefore(cyContainer, diagramBox.nextSibling);
    }

    cyContainer.innerHTML = "";

    const elements = [];
    
    states.forEach(state => {
        let classes = acceptedStates.has(state) ? 'accept' : '';
        elements.push({ data: { id: state }, classes: classes });
    });

    for (const fromState in transitions) {
        for (const symbol in transitions[fromState]) {
            let toStates = transitions[fromState][symbol];
            if (typeof toStates === "string") toStates = [toStates];
            
            toStates.forEach(toState => {
                const edgeId = `${fromState}-${toState}-${symbol}`;
                elements.push({
                    data: {
                        id: edgeId,
                        source: fromState,
                        target: toState,
                        label: symbol
                    }
                });
            });
        }
    }

    cytoscape({
        container: cyContainer,
        elements: elements,
        style: [
            {
                selector: 'node',
                style: {
                    'label': 'data(id)',
                    'background-color': '#1e293b',
                    'border-width': 2,
                    'border-color': '#60a5fa',
                    'color': '#ffffff',
                    'text-valign': 'center',
                    'width': '60px',
                    'height': '60px',
                    'font-size': '18px',
                    'font-weight': 'bold'
                }
            },
            {
                selector: 'node.accept',
                style: {
                    'border-width': 4,
                    'border-color': '#34d399',
                    'border-style': 'double'
                }
            },
            {
                selector: 'edge',
                style: {
                    'width': 2,
                    'line-color': '#94a3b8',
                    'target-arrow-color': '#94a3b8',
                    'target-arrow-shape': 'triangle',
                    'curve-style': 'bezier',
                    'label': 'data(label)',
                    'font-size': '16px',
                    'color': '#ffffff',
                    'text-background-color': '#1e293b',
                    'text-background-opacity': 1,
                    'text-background-padding': '6px',
                    'text-background-shape': 'roundrectangle',
                    'text-rotation': 'autorotate',
                    'curve-style': 'bezier',
                    'control-point-step-size': 60
                }
            },
            {
                selector: 'edge[source = "target"]',
                style: {
                    'curve-style': 'bezier',
                    'control-point-step-size': 50
                }
            }
        ],
        layout: {
            name: 'breadthfirst',
            directed: true,
            padding: 50,
            spacingFactor: 1.5,
            animate: false
        }
    });
}