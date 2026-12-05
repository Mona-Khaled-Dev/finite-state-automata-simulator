def nfa_union(nfa1, nfa2):
    """Union via new start state with ε-transitions to both starts."""
    # Rename states to avoid collisions
    def rename(nfa, prefix):
        mapping = {s: f"{prefix}{s}" for s in nfa.states}
        new_trans = {}
        for (s, sym), targets in nfa.transitions.items():
            new_trans[(mapping[s], sym)] = {mapping[t] for t in targets}
        return (set(mapping.values()), nfa.alphabet, new_trans,
                mapping[nfa.start], {mapping[a] for a in nfa.accepts})

    s1, a1, t1, st1, f1 = rename(nfa1, "A_")
    s2, a2, t2, st2, f2 = rename(nfa2, "B_")

    new_start = "S"
    transitions = defaultdict(set)
    transitions.update(t1)
    for k, v in t2.items():
        transitions[k] |= v
    transitions[(new_start, None)] = {st1, st2}

    return NFA(s1 | s2 | {new_start}, a1 | a2, dict(transitions), new_start, f1 | f2)

def determinize(nfa):
    start_closure = frozenset(nfa.epsilon_closure({nfa.start}))
    dfa_states = {start_closure}
    dfa_trans = {}
    queue = [start_closure]
    while queue:
        cur = queue.pop()
        for sym in nfa.alphabet:
            nxt = frozenset(nfa.epsilon_closure(nfa.move(cur, sym)))
            if not nxt:
                continue
            dfa_trans[(cur, sym)] = nxt
            if nxt not in dfa_states:
                dfa_states.add(nxt)
                queue.append(nxt)
    dfa_accepts = {s for s in dfa_states if s & nfa.accepts}
    return DFA(dfa_states, nfa.alphabet, dfa_trans, start_closure, dfa_accepts)

def dfa_product(d1, d2, accept_fn):
    """accept_fn takes (bool_accept1, bool_accept2) -> bool for new accept state."""
    start = (d1.start, d2.start)
    states = {start}
    trans = {}
    queue = [start]
    while queue:
        cur = queue.pop()
        s1, s2 = cur
        for sym in d1.alphabet & d2.alphabet:
            n1 = d1.transitions.get((s1, sym))
            n2 = d2.transitions.get((s2, sym))
            if n1 is None or n2 is None:
                continue
            nxt = (n1, n2)
            trans[(cur, sym)] = nxt
            if nxt not in states:
                states.add(nxt)
                queue.append(nxt)
    accepts = {s for s in states if accept_fn(s[0] in d1.accepts, s[1] in d2.accepts)}
    return DFA(states, d1.alphabet & d2.alphabet, trans, start, accepts)


def dfa_intersection(d1, d2):
    return dfa_product(d1, d2, lambda a, b: a and b)

def dfa_union(d1, d2):
    return dfa_product(d1, d2, lambda a, b: a or b)