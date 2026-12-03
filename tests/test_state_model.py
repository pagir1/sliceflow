# Exhaustive model check of the order state machine.
# We explore EVERY reachable situation (state + paid flag + item count)
# by trying EVERY event with EVERY role, like a small model checker.
# Then we check that the safety invariants hold in all of them.
from itertools import product

from core.order_state import (FINAL_STATES, TRANSITIONS, Event, Role, State,
                              TransitionError, next_state)


def explore():
    """Breadth-first search over (state, is_paid, item_count)."""
    start = (State.DRAFT, False, 0)
    seen = {start}
    edges = []
    frontier = [start]
    while frontier:
        state, paid, items = frontier.pop(0)
        # Environment actions that are not state changes:
        # adding an item (only in Draft) and paying (only before Completed).
        moves = []
        if state == State.DRAFT and items < 2:
            moves.append(("ADD_ITEM", (state, paid, items + 1)))
        if not paid and state not in FINAL_STATES:
            moves.append(("PAY", (state, True, items)))
        for event, role in product(Event, Role):
            try:
                new = next_state(state, event, role, item_count=items, is_paid=paid)
            except TransitionError:
                continue
            moves.append(((event, role), (new, paid, items)))
        for label, nxt in moves:
            edges.append(((state, paid, items), label, nxt))
            if nxt not in seen:
                seen.add(nxt)
                frontier.append(nxt)
    return seen, edges


SEEN, EDGES = explore()


def test_every_state_is_reachable():
    assert {s for s, _, _ in SEEN} == set(State)


def test_inv5_completed_orders_are_always_paid():
    for state, paid, _ in SEEN:
        if state == State.COMPLETED:
            assert paid


def test_inv6_final_states_have_no_way_out():
    for (state, _, _), label, (new, _, _) in EDGES:
        if state in FINAL_STATES and label not in ("ADD_ITEM", "PAY"):
            assert False, f"{state} moved to {new} by {label}"


def test_inv7_items_only_change_in_draft():
    for (state, _, items), label, (_, _, new_items) in EDGES:
        if new_items != items:
            assert state == State.DRAFT


def test_kitchen_never_receives_an_empty_order():
    for state, _, items in SEEN:
        if state in (State.SUBMITTED, State.IN_OVEN, State.READY, State.COMPLETED):
            assert items >= 1


def test_every_allowed_transition_is_used_and_nothing_else():
    used = {(s, label[0]) for (s, _, _), label, _ in EDGES if isinstance(label, tuple)}
    assert used == set(TRANSITIONS)


def test_each_transition_has_exactly_one_role():
    for (_, event), (_, roles) in TRANSITIONS.items():
        assert len(roles) == 1, event
