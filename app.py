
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


if __name__ == "__main__":
    app.run(debug=True)
