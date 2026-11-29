
epsilon = 'ε'

class NFA:
    def __init__(self, states, alphabet, transition, start_state, accepted_states):
        self.states = states
        self.alphabet = alphabet
        self.transition = transition
        self.start_state = start_state
        self.accepted_states = accepted_states

    def accepted_string(self, test_string):
        current_states = {
            self.start_state}

        for input_symbol in test_string:
            next_states = set()
            for state in current_states:
                if state in self.transition and input_symbol in self.transition[
                    state]:
                    next_states.update(self.transition[state][input_symbol])
            current_states = next_states

        for state in current_states:
            if state in self.accepted_states:
                return True
        return False

def nfa_from_formal_definition(states, alphabet, transition, start_state, accepted_states):
    states = set(states)
    alphabet = set(alphabet)
    accepted_states = set(accepted_states)

    alphabet.add(epsilon)

    nfa=NFA(states, alphabet, transition, start_state, accepted_states)
    return nfa

def nfa_for_frontend(nfa):
    transitions = []
    for state in nfa.transition:
        for symbol in nfa.transition[state]:
            for target in nfa.transition[state][symbol]:
                transitions.append({"from": state, "to": target, "symbol": symbol})

    return {
        "states": sorted(nfa.states),
        "alphabet": sorted(nfa.alphabet),
        "transitions": transitions,
        "start_state": nfa.start_state,
        "accept_states": sorted(nfa.accepted_states),
    }
