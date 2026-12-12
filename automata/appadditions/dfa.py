class DFA:
    def __init__(self, states, alphabet, transition, start_state, accepted_states):
        self.states = states
        self.alphabet = alphabet
        self.transition = transition
        self.start_state = start_state
        self.accepted_states = accepted_states

    def simulate_string(self, test_string):
        current_state = self.start_state

        for input_symbol in test_string:

            if input_symbol not in self.alphabet:
                return False, None

            if current_state not in self.transition or input_symbol not in self.transition[current_state]:
                return False, None

            current_state = self.transition[current_state][input_symbol]

        return current_state in self.accepted_states, current_state

    def accepted_string(self, test_string):
        is_accepted, final_state = self.simulate_string(test_string)
        return is_accepted


def dfa_from_formal_definition(states, alphabet, transition, start_state, accepted_states):
    states = set(states)
    alphabet = set(alphabet)
    accepted_states = set(accepted_states)

    if start_state not in states:
        raise ValueError("start_state must be in states")
    if not accepted_states.issubset(states):
        raise ValueError("accepted_states must be a subset of states")

    for state in transition:
        if state not in states:
            raise ValueError(f"Unknown state in transition: {state}")
        for symbol, target in transition[state].items():
            if symbol not in alphabet:
                raise ValueError(f"Symbol '{symbol}' not in alphabet")
            if isinstance(target, (set, list, tuple)):
                raise ValueError(
                    f"DFA must have exactly one target for ({state}, {symbol})"
                )
            if target not in states:
                raise ValueError(f"Unknown target state: {target}")

    dfa = DFA(states, alphabet, transition, start_state, accepted_states)
    return dfa


def dfa_for_frontend(dfa):
    transitions = []
    for state in dfa.transition:
        for symbol in dfa.transition[state]:
            target = dfa.transition[state][symbol]
            transitions.append({"from": state, "to": target, "symbol": symbol})

    return {
        "states": sorted(dfa.states),
        "alphabet": sorted(dfa.alphabet),
        "transitions": transitions,
        "start_state": dfa.start_state,
        "accept_states": sorted(dfa.accepted_states),
    }