# Property-based tests (Hypothesis).
# Instead of one hand-picked example, Hypothesis generates 1,000 random inputs
# per test and checks that the invariants hold for every one of them.
from hypothesis import given, settings, strategies as st

from core.payment import cash_change, parse_dollars
from core.pricing import (SIDES, SIZE_PRICE, TOPPING_PRICE, order_totals,
                          pizza_price, tax_cents, topping_cost)

MANY = settings(max_examples=1000, deadline=None)

sizes = st.sampled_from(sorted(SIZE_PRICE))
sides = st.sampled_from(SIDES)
toppings = st.lists(st.tuples(st.text(min_size=1, max_size=8), sides), max_size=12)
lines = st.lists(
    st.tuples(st.integers(min_value=0, max_value=100_00),   # unit price, cents
              st.integers(min_value=1, max_value=20)),      # quantity
    max_size=15,
)


@MANY
@given(lines)
def test_inv1_money_is_whole_non_negative_cents(order_lines):
    totals = order_totals(order_lines)
    for value in totals.values():
        assert isinstance(value, int)
        assert value >= 0


@MANY
@given(lines)
def test_inv2_subtotal_is_sum_of_line_totals(order_lines):
    expected = sum(price * qty for price, qty in order_lines)
    assert order_totals(order_lines)["subtotal"] == expected


@MANY
@given(lines)
def test_inv3_total_is_subtotal_plus_tax(order_lines):
    t = order_totals(order_lines)
    assert t["total"] == t["subtotal"] + t["tax"]


@MANY
@given(st.integers(min_value=0, max_value=10_000_000))
def test_tax_is_within_half_a_cent_of_exact_six_percent(subtotal):
    # exact tax = subtotal * 6 / 100 ; compare in hundredths of a cent, no floats
    error = abs(tax_cents(subtotal) * 100 - subtotal * 6)
    assert error <= 50


@MANY
@given(st.integers(min_value=0, max_value=1_000_000),
       st.integers(min_value=0, max_value=1_000_000))
def test_inv4_change_is_given_minus_total(total, extra):
    given_cents = total + extra
    change = cash_change(total, given_cents)
    assert change == given_cents - total
    assert change >= 0


@MANY
@given(sizes, toppings)
def test_pizza_price_is_base_plus_each_topping(size, chosen):
    expected = SIZE_PRICE[size] + sum(topping_cost(size, side) for _, side in chosen)
    assert pizza_price(size, chosen) == expected
    assert pizza_price(size, chosen) >= SIZE_PRICE[size]


@MANY
@given(sizes)
def test_two_halves_never_cost_less_than_whole(size):
    half = topping_cost(size, "LEFT")
    assert half == topping_cost(size, "RIGHT")
    assert 2 * half >= TOPPING_PRICE[size]          # half rounds UP
    assert 2 * half - TOPPING_PRICE[size] <= 1      # by at most one cent


@MANY
@given(st.integers(min_value=0, max_value=99_999_99))
def test_parse_dollars_round_trip(cents):
    text = f"{cents // 100}.{cents % 100:02d}"
    assert parse_dollars(text) == cents
    assert parse_dollars("$" + text) == cents
