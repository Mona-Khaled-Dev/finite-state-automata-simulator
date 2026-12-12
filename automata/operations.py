from automata.appadditions.dfa import dfa_from_formal_definition
from automata.appadditions.nfa import NFA, nfa_from_formal_definition, epsilon


def make_complete(dfa, alphabet=None):
    if alphabet is None:
        alphabet = dfa.alphabet

    dead_state = "dead"
    states = set(dfa.states)
    transition = {}
    needs_dead_state = False

    for state in dfa.states:
        transition[state] = {}
        for symbol in alphabet:
            target = dfa.transition.get(state, {}).get(symbol)
            if target is None:
                target = dead_state
                needs_dead_state = True
            transition[state][symbol] = target

    if needs_dead_state:
        states.add(dead_state)
        transition[dead_state] = {}
        for symbol in alphabet:
            transition[dead_state][symbol] = dead_state

    return dfa_from_formal_definition(states, alphabet, transition, dfa.start_state, dfa.accepted_states)


def nfa_to_dfa(nfa):
    alphabet = set(nfa.alphabet)
    alphabet.discard(epsilon)
    alphabet.discard("epsilon")

    start_group = nfa.add_epsilon_moves({nfa.start_state})

    states = set()
    transition = {}
    accepted_states = set()
    groups_to_visit = [start_group]

    while groups_to_visit:
        group = groups_to_visit.pop()
        name = group_name(group)

        if name in states:
            continue
        states.add(name)

        if len(group & nfa.accepted_states) > 0:
            accepted_states.add(name)

        transition[name] = {}
        for symbol in alphabet:
            next_group = set()
            for state in group:
                next_group.update(nfa.find_next_states(state, symbol))
            next_group = nfa.add_epsilon_moves(next_group)

            transition[name][symbol] = group_name(next_group)
            groups_to_visit.append(next_group)

    return dfa_from_formal_definition(states, alphabet, transition, group_name(start_group), accepted_states)


def group_name(group):
    return "{" + " ".join(sorted(group)) + "}"


def to_dfa(automaton):
    if isinstance(automaton, NFA):
        return nfa_to_dfa(automaton)
    return automaton


def product_construction(automaton1, automaton2, operation):
    dfa1 = to_dfa(automaton1)
    dfa2 = to_dfa(automaton2)

    alphabet = dfa1.alphabet | dfa2.alphabet
    dfa1 = make_complete(dfa1, alphabet)
    dfa2 = make_complete(dfa2, alphabet)

    states = set()
    transition = {}
    accepted_states = set()

    for state1 in dfa1.states:
        for state2 in dfa2.states:
            name = pair_name(state1, state2)
            states.add(name)

            accepted1 = state1 in dfa1.accepted_states
            accepted2 = state2 in dfa2.accepted_states

            if operation == "union" and (accepted1 or accepted2):
                accepted_states.add(name)
            if operation == "intersection" and (accepted1 and accepted2):
                accepted_states.add(name)

            transition[name] = {}
            for symbol in alphabet:
                next1 = dfa1.transition[state1][symbol]
                next2 = dfa2.transition[state2][symbol]
                transition[name][symbol] = pair_name(next1, next2)

    start_state = pair_name(dfa1.start_state, dfa2.start_state)
    return dfa_from_formal_definition(states, alphabet, transition, start_state, accepted_states)


def pair_name(state1, state2):
    return "(" + state1 + " " + state2 + ")"


def union(automaton1, automaton2):
    return product_construction(automaton1, automaton2, "union")


def intersection(automaton1, automaton2):
    return product_construction(automaton1, automaton2, "intersection")


def complement(automaton):
    dfa = make_complete(to_dfa(automaton))
    accepted_states = dfa.states - dfa.accepted_states
    return dfa_from_formal_definition(dfa.states, dfa.alphabet, dfa.transition, dfa.start_state, accepted_states)


def copy_with_prefix(automaton, prefix):
    states = set()
    for state in automaton.states:
        states.add(prefix + state)

    transition = {}
    for state in automaton.transition:
        transition[prefix + state] = {}
        for symbol in automaton.transition[state]:
            targets = automaton.transition[state][symbol]
            if isinstance(targets, str):
                targets = [targets]
            new_targets = []
            for target in targets:
                new_targets.append(prefix + target)
            transition[prefix + state][symbol] = new_targets

    start_state = prefix + automaton.start_state

    accepted_states = set()
    for state in automaton.accepted_states:
        accepted_states.add(prefix + state)

    return states, transition, start_state, accepted_states


def add_epsilon_move(transition, from_state, to_state):
    if from_state not in transition:
        transition[from_state] = {}
    if epsilon not in transition[from_state]:
        transition[from_state][epsilon] = []
    transition[from_state][epsilon].append(to_state)


def concatenation(automaton1, automaton2):
    states1, transition1, start1, accepted1 = copy_with_prefix(automaton1, "A_")
    states2, transition2, start2, accepted2 = copy_with_prefix(automaton2, "B_")

    states = states1 | states2
    transition = {}
    transition.update(transition1)
    transition.update(transition2)

    for state in accepted1:
        add_epsilon_move(transition, state, start2)

    alphabet = automaton1.alphabet | automaton2.alphabet
    return nfa_from_formal_definition(states, alphabet, transition, start1, accepted2)


def star(automaton):
    states, transition, old_start, old_accepted = copy_with_prefix(automaton, "A_")

    new_start = "start"
    states.add(new_start)
    add_epsilon_move(transition, new_start, old_start)

    for state in old_accepted:
        add_epsilon_move(transition, state, old_start)

    accepted_states = old_accepted | {new_start}
    return nfa_from_formal_definition(states, automaton.alphabet, transition, new_start, accepted_states)