epsilon = "ε"


class NFA:
    def __init__(self, states, alphabet, transition, start_state, accepted_states):
        self.states = states
        self.alphabet = alphabet
        self.transition = transition
        self.start_state = start_state
        self.accepted_states = accepted_states

    def find_next_states(self, state, symbol):
        next_states = self.transition.get(state, {}).get(symbol, [])
        if isinstance(next_states, str):
            next_states = [next_states]
        return next_states

    def add_epsilon_moves(self, states):

        all_states = set(states)
        states_to_visit = list(states)

        while states_to_visit:
            state = states_to_visit.pop()
            epsilon_targets = self.find_next_states(state, "ε") + self.find_next_states(state, "epsilon")

            for new_state in epsilon_targets:
                if new_state not in all_states:
                    all_states.add(new_state)
                    states_to_visit.append(new_state)

        return all_states

    def simulate_string(self, test_string):
        current_states = self.add_epsilon_moves({self.start_state})

        for symbol in test_string:
            next_states = set()
            for state in current_states:
                next_states.update(self.find_next_states(state, symbol))
            current_states = self.add_epsilon_moves(next_states)

        ended_in_accepting_state = len(current_states & self.accepted_states) > 0
        return ended_in_accepting_state, current_states

    def accepted_string(self, test_string):
        is_accepted, final_states = self.simulate_string(test_string)
        return is_accepted

def nfa_from_formal_definition(states, alphabet, transition, start_state, accepted_states):
    states = set(states)
    alphabet = set(alphabet)
    accepted_states = set(accepted_states)

    alphabet.add(epsilon)

    if start_state not in states:
        raise ValueError("start_state must be in states")

    return NFA(states, alphabet, transition, start_state, accepted_states)


def nfa_for_frontend(nfa):
    transitions = []
    for from_state in nfa.transition:
        for symbol in nfa.transition[from_state]:
            for to_state in nfa.find_next_states(from_state, symbol):
                transitions.append({"from": from_state, "to": to_state, "symbol": symbol})

    return {
        "states": sorted(nfa.states),
        "alphabet": sorted(nfa.alphabet),
        "transitions": transitions,
        "start_state": nfa.start_state,
        "accept_states": sorted(nfa.accepted_states),
    }