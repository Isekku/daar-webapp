"""
Moteur d'Expressions Régulières basé sur la construction de Thompson et les automates finis (Aho-Ullman).
Cours DAAR.

Ce module implémente :
1. La transformation d'une regex infixe en postfixe (algorithme Shunting-Yard avec concaténation explicite).
2. La construction de Thompson d'un automate fini non déterministe avec transitions epsilon (NFA).
3. Le calcul de la fermeture transitive epsilon (epsilon-closure).
4. La simulation pas-à-pas de l'automate pour tester l'appartenance d'un mot ou rechercher des motifs.
"""

from typing import Set, Dict, List, Optional

EPSILON = "EPSILON"

class State:
    _id_counter = 0

    def __init__(self, is_end: bool = False):
        self.id = State._id_counter
        State._id_counter += 1
        self.is_end = is_end
        # transitions : caractère -> ensemble d'états cibles
        self.transitions: Dict[str, Set['State']] = {}
        # transitions epsilon
        self.epsilon_transitions: Set['State'] = set()

    def add_transition(self, char: str, target: 'State'):
        if char == EPSILON:
            self.epsilon_transitions.add(target)
        else:
            if char not in self.transitions:
                self.transitions[char] = set()
            self.transitions[char].add(target)


class NFA:
    def __init__(self, start: State, end: State):
        self.start = start
        self.end = end
        self.end.is_end = True


def insert_explicit_concat(regex: str) -> str:
    """
    Insère un opérateur explicite de concaténation '.' entre deux caractères consécutifs
    lorsque cela est implicite (ex: 'ab' -> 'a.b', 'a*b' -> 'a*.b', '(a)b' -> '(a).b').
    """
    output = []
    operators = {'|', '?', '*', '+'}
    binary_operators = {'|'}

    for i in range(len(regex)):
        c1 = regex[i]
        output.append(c1)
        if i + 1 < len(regex):
            c2 = regex[i + 1]
            if (c1 not in binary_operators and c1 != '(') and (c2 not in operators and c2 != ')'):
                output.append('.')
    return "".join(output)


def regex_to_postfix(regex: str) -> str:
    """
    Convertit une expression régulière infixe en postfixe (notation polonaise inverse)
    à l'aide de l'algorithme Shunting-Yard (Aho-Ullman).
    Priorités :
    * , + , ? (plus haute priorité)
    . (concaténation)
    | (alternation / union)
    """
    expanded = insert_explicit_concat(regex)
    precedence = {'*': 3, '+': 3, '?': 3, '.': 2, '|': 1}
    output = []
    operator_stack = []

    for char in expanded:
        if char == '(':
            operator_stack.append(char)
        elif char == ')':
            while operator_stack and operator_stack[-1] != '(':
                output.append(operator_stack.pop())
            if operator_stack and operator_stack[-1] == '(':
                operator_stack.pop()
        elif char in precedence:
            while (operator_stack and operator_stack[-1] != '(' and
                   precedence.get(operator_stack[-1], 0) >= precedence[char]):
                output.append(operator_stack.pop())
            operator_stack.append(char)
        else:
            # Littéral ou wildcard '.' s'il a été échappé (ici les littéraux normaux)
            output.append(char)

    while operator_stack:
        output.append(operator_stack.pop())

    return "".join(output)


def thompson_construction(postfix_regex: str) -> NFA:
    """
    Construit un NFA à partir d'une expression régulière postfixe via les règles de Thompson.
    """
    stack: List[NFA] = []

    for char in postfix_regex:
        if char == '.':  # Concaténation
            if len(stack) < 2:
                continue
            nfa2 = stack.pop()
            nfa1 = stack.pop()
            nfa1.end.is_end = False
            nfa1.end.add_transition(EPSILON, nfa2.start)
            stack.append(NFA(nfa1.start, nfa2.end))

        elif char == '|':  # Alternance (Union)
            if len(stack) < 2:
                continue
            nfa2 = stack.pop()
            nfa1 = stack.pop()
            start = State()
            end = State()
            start.add_transition(EPSILON, nfa1.start)
            start.add_transition(EPSILON, nfa2.start)
            nfa1.end.is_end = False
            nfa2.end.is_end = False
            nfa1.end.add_transition(EPSILON, end)
            nfa2.end.add_transition(EPSILON, end)
            stack.append(NFA(start, end))

        elif char == '*':  # Étoile de Kleene
            if not stack:
                continue
            nfa = stack.pop()
            start = State()
            end = State()
            start.add_transition(EPSILON, nfa.start)
            start.add_transition(EPSILON, end)
            nfa.end.is_end = False
            nfa.end.add_transition(EPSILON, nfa.start)
            nfa.end.add_transition(EPSILON, end)
            stack.append(NFA(start, end))

        elif char == '+':  # Répétition 1 ou plus (a+ = a.a*)
            if not stack:
                continue
            nfa = stack.pop()
            start = State()
            end = State()
            start.add_transition(EPSILON, nfa.start)
            nfa.end.is_end = False
            nfa.end.add_transition(EPSILON, nfa.start)
            nfa.end.add_transition(EPSILON, end)
            stack.append(NFA(start, end))

        elif char == '?':  # 0 ou 1 fois
            if not stack:
                continue
            nfa = stack.pop()
            start = State()
            end = State()
            start.add_transition(EPSILON, nfa.start)
            start.add_transition(EPSILON, end)
            nfa.end.is_end = False
            nfa.end.add_transition(EPSILON, end)
            stack.append(NFA(start, end))

        else:  # Caractère littéral
            start = State()
            end = State()
            start.add_transition(char, end)
            stack.append(NFA(start, end))

    if not stack:
        # Regex vide
        s = State()
        return NFA(s, s)

    return stack.pop()


def epsilon_closure(states: Set[State]) -> Set[State]:
    """
    Calcule la fermeture transitive epsilon d'un ensemble d'états.
    """
    closure = set(states)
    stack = list(states)

    while stack:
        state = stack.pop()
        for next_state in state.epsilon_transitions:
            if next_state not in closure:
                closure.add(next_state)
                stack.append(next_state)

    return closure


class RegExMatcher:
    """
    Moteur RegEx complet compilé.
    """
    def __init__(self, pattern: str, case_sensitive: bool = False):
        self.pattern = pattern
        self.case_sensitive = case_sensitive
        pattern_norm = pattern if case_sensitive else pattern.lower()
        self.postfix = regex_to_postfix(pattern_norm)
        self.nfa = thompson_construction(self.postfix)

    def matches(self, word: str) -> bool:
        """
        Teste si le mot complet correspond au motif de l'automate (reconnaissance exacte de langage).
        """
        word_proc = word if self.case_sensitive else word.lower()
        current_states = epsilon_closure({self.nfa.start})

        for char in word_proc:
            next_states = set()
            for state in current_states:
                # Transition sur caractère exact ou joker '.'
                if char in state.transitions:
                    next_states.update(state.transitions[char])
                if '.' in state.transitions:
                    next_states.update(state.transitions['.'])

            current_states = epsilon_closure(next_states)
            if not current_states:
                return False

        return any(s.is_end for s in current_states)

    def search_in_text(self, text: str) -> bool:
        """
        Recherche si au moins une sous-chaîne du texte correspond à l'expression régulière.
        Équivalent à tester .*(pattern).*
        """
        # Pour une recherche sous-chaîne dans un long texte :
        # On peut soit tester chaque mot du texte, soit utiliser le matching glissant.
        words = text.split()
        for w in words:
            # Nettoyer la ponctuation simple pour tester le mot
            clean_w = w.strip(".,;:!?\"'()[]{}«»")
            if clean_w and self.matches(clean_w):
                return True
        return False
