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

class NFAState:
    def __init__(self, name):
        self.name = name
        self.transitions = {}

class RegexParser:
    def __init__(self, text):
        test = text.replace("epsilon", "ε")
        self.text = test.replace(" ", "")
        self.pos = 0
        self.counter = 0

    def make_state(self):
        s = NFAState(f"q{self.counter}")
        self.counter += 1
        return s

    def parse(self):
        start, end = self.parse_expr()
        return start, end

    def parse_expr(self):
        # Handles Union (a|b)
        start, end = self.parse_concat()
        while self.pos < len(self.text) and self.text[self.pos] == '|':
            self.pos += 1
            s2, e2 = self.parse_concat()
            new_start = self.make_state()
            new_end = self.make_state()
            new_start.transitions['ε'] = [start, s2]
            end.transitions['ε'] = [new_end]
            e2.transitions['ε'] = [new_end]
            start, end = new_start, new_end
        return start, end

    def parse_concat(self):
        # Concatenation 
        start, end = self.parse_repeat()
        while self.pos < len(self.text) and self.text[self.pos] not in {'|', ')'}:
            s2, e2 = self.parse_repeat()
            end.transitions['ε'] = [s2]
            end = e2
        return start, end

    def parse_repeat(self):
        # Star (*) and Plus (+)
        start, end = self.parse_base()
        while self.pos < len(self.text) and self.text[self.pos] in {'*', '+'}:
            op = self.text[self.pos]
            self.pos += 1
            new_start = self.make_state()
            new_end = self.make_state()
            
            if op == '*':
                new_start.transitions['ε'] = [start, new_end]
                end.transitions['ε'] = [start, new_end]
            elif op == '+':
                new_start.transitions['ε'] = [start]
                end.transitions['ε'] = [start, new_end]
                
            start, end = new_start, new_end
        return start, end

    def parse_base(self):
        if self.pos >= len(self.text):
            raise ValueError("Unexpected end of regex")
            
        char = self.text[self.pos]
        if char == '(':
            self.pos += 1
            start, end = self.parse_expr()
            if self.pos < len(self.text) and self.text[self.pos] == ')':
                self.pos += 1
            return start, end
        else:
            self.pos += 1
            start = self.make_state()
            end = self.make_state()
            if char == 'ε':
                start.transitions['ε'] = [end]
            else:
                start.transitions[char] = [end]
            return start, end

@app.route("/api/regex/check", methods=["POST"])
def api_regex_check():
    data = request.get_json()
    pattern = data.get("regex", "")
    test_str = data.get("test_string", "")
    
    try:
        import re
        python_pattern = pattern.replace("epsilon", "ε").replace('ε', '')

        accepted = bool(re.fullmatch(python_pattern, test_str))
        
        parser = RegexParser(pattern)
        start_node, end_node = parser.parse()
        
        # Extracts NFA data
        nfa_states = []
        nfa_transitions = {}
        visited = set()
        queue = [start_node]
        
        while queue:
            curr = queue.pop(0)
            if curr.name in visited: continue
            visited.add(curr.name)
            nfa_states.append(curr.name)
            nfa_transitions[curr.name] = curr.transitions
            
            for char, targets in curr.transitions.items():
                for t in targets:
                    if t.name not in visited:
                        queue.append(t)

        # We need epsilon closure to convert NFA to DFA
        def epsilon_closure(states):
            closure = set(states)
            stack = list(states)
            while stack:
                s = stack.pop()
                for t in nfa_transitions.get(s, {}).get('ε', []):
                    if t.name not in closure:
                        closure.add(t.name)
                        stack.append(t.name)
            return frozenset(closure)

        # Start DFA state is the epsilon closure of NFA start state
        start_closure = epsilon_closure({start_node.name})
        
        dfa_states = {start_closure}
        dfa_transitions = []
        dfa_accept = set()
        
        dfa_queue = [start_closure]
        state_names = {start_closure: "q0"}
        counter = 1

        while dfa_queue:
            curr_closure = dfa_queue.pop(0)
            curr_name = state_names[curr_closure]
            
            if end_node.name in curr_closure:
                dfa_accept.add(curr_name)
                
            # All possible characters
            chars = set()
            for s in curr_closure:
                for char in nfa_transitions.get(s, {}).keys():
                    if char != 'ε':
                        chars.add(char)
                        
            for char in chars:
                next_states = set()
                for s in curr_closure:
                    for t in nfa_transitions.get(s, {}).get(char, []):
                        next_states.add(t.name)
                
                next_closure = epsilon_closure(next_states)
                if not next_closure:
                    continue
                    
                if next_closure not in state_names:
                    state_names[next_closure] = f"q{counter}"
                    counter += 1
                    dfa_states.add(next_closure)
                    dfa_queue.append(next_closure)
                    
                dfa_transitions.append({
                    "from": curr_name, 
                    "to": state_names[next_closure], 
                    "label": char
                })

        return jsonify({
            "success": True, 
            "accepted": accepted,
            "message": "String Accepted" if accepted else "String Rejected",
            "automaton": {
                "states": [state_names[s] for s in dfa_states if s != frozenset({})],
                "transition": dfa_transitions,
                "start_state": "q0",
                "accepted_states": list(dfa_accept)
            }
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 400
    
if __name__ == "__main__":
        app.run(debug=True)