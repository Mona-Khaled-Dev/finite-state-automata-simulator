from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

EPSILONS = {"", "ε", "eps", "epsilon", "lambda", "λ"}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/simulate")
def simulate_page():
    return render_template("simulate.html")


@app.route("/api/simulate", methods=["POST"])
def api_simulate():
    data = request.get_json(force=True)
    # Put your DFA/NFA simulation logic here or call your automata classes
    return jsonify({"accepted": False, "steps": [], "flat_transitions": []})


if __name__ == "__main__":
    app.run(debug=True)