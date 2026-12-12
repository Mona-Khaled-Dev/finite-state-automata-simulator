from flask import Flask, render_template, request, jsonify


from automata.appadditions.nfa import nfa_from_formal_definition
from automata.appadditions.dfa import dfa_from_formal_definition
from automata.appadditions.nfa import NFA
from automata.operations import union, intersection, complement, concatenation, star

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/dfa/check", methods=["POST"])
def check_dfa():
    try:
        data = request.get_json()

        states = data["states"]
        alphabet = data["alphabet"]
        transition = data["transition"]
        start_state = data["start_state"]
        accepted_states = data["accepted_states"]
        test_string = data["test_string"]

        dfa = dfa_from_formal_definition(
            states,
            alphabet,
            transition,
            start_state,
            accepted_states
        )

        result, final_state = dfa.simulate_string(test_string)

        return jsonify({
            "success": True,
            "accepted": result,
            "current_state": final_state,
            "message": "String Accepted" if result else "String Rejected"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 400



@app.route("/api/nfa/check", methods=["POST"])
def api_nfa_check():
    payload = request.get_json(silent=True) or {}

    try:
        states = [s.strip() for s in payload.get("states", []) if str(s).strip()]
        alphabet = [a.strip() for a in payload.get("alphabet", []) if str(a).strip()]
        transition = payload.get("transition", {})
        start_state = str(payload.get("start_state", "")).strip()
        accepted_states = [s.strip() for s in payload.get("accepted_states", []) if str(s).strip()]
        test_string = str(payload.get("test_string", ""))

        nfa = nfa_from_formal_definition(states, alphabet, transition, start_state, accepted_states)

        if hasattr(nfa, "simulate_string"):
            accepted, current_states = nfa.simulate_string(test_string)
        elif hasattr(nfa, "accepted_string"):
            accepted = bool(nfa.accepted_string(test_string))
            current_states = []
        else:
            raise AttributeError("NFA class needs an accepted_string method")

        return jsonify({
            "success": True,
            "accepted": accepted,
            "current_states": sorted(current_states) if current_states else [],
            "message": "String Accepted" if accepted else "String Rejected",
        })

    except Exception as exc:
        return jsonify({
            "success": False,
            "accepted": False,
            "current_states": [],
            "message": f"Error: {exc}",
        }), 400


def build_nfa(definition):
    return nfa_from_formal_definition(
        definition["states"],
        definition["alphabet"],
        definition["transition"],
        definition["start_state"],
        definition["accepted_states"]
    )


@app.route("/api/operations/run", methods=["POST"])
def run_operation():
    try:
        data = request.get_json()

        operation = data["operation"]
        test_string = data["test_string"]

        automaton1 = build_nfa(data["automaton1"])

        if operation == "union":
            result = union(automaton1, build_nfa(data["automaton2"]))
        elif operation == "intersection":
            result = intersection(automaton1, build_nfa(data["automaton2"]))
        elif operation == "concatenation":
            result = concatenation(automaton1, build_nfa(data["automaton2"]))
        elif operation == "complement":
            result = complement(automaton1)
        elif operation == "star":
            result = star(automaton1)
        else:
            raise ValueError(f"Unknown operation: {operation}")

        accepted, final = result.simulate_string(test_string)

        if isinstance(result, NFA):
            current_states = sorted(final)
        elif final is None:
            current_states = []
        else:
            current_states = [final]

        return jsonify({
            "success": True,
            "accepted": accepted,
            "current_states": current_states,
            "automaton": {
                "states": sorted(result.states),
                "transition": result.transition,
                "start_state": result.start_state,
                "accepted_states": sorted(result.accepted_states)
            },
            "message": "String Accepted" if accepted else "String Rejected"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 400


if __name__ == "__main__":
        app.run(debug=True)