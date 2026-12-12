
from flask import Flask, render_template, request, jsonify


from automata.appadditions.nfa import nfa_from_formal_definition
from automata.appadditions.dfa import dfa_from_formal_definition

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dfa")
def dfa_page():
    return render_template("dfa.html")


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

        result = dfa.accepted_string(test_string)

        return jsonify({
            "success": True,
            "accepted": result,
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

        # Compute reachable/active states if your NFA class exposes a helper; fallback to boolean check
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
if __name__ == "__main__":
        app.run(debug=True)