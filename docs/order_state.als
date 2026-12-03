-- SliceFlow order state machine, written in Alloy 6.
-- Open in Alloy Analyzer 6 and press Execute to check each assertion.

abstract sig State {}
one sig Draft, Submitted, InOven, Ready, Completed, Cancelled extends State {}
abstract sig Role {}
one sig Cashier, Kitchen, Manager extends Role {}

sig Order {
  var state : one State,
  var paid  : one Bool,
  var items : Int
}
abstract sig Bool {}
one sig True, False extends Bool {}

fun finals : set State { Completed + Cancelled }

pred init [o : Order] { o.state = Draft and o.paid = False and o.items = 0 }

pred unchanged [o : Order] { o.state' = o.state and o.paid' = o.paid and o.items' = o.items }

pred addItem [o : Order] {
  o.state = Draft and o.items' = plus[o.items, 1] and o.state' = o.state and o.paid' = o.paid }
pred pay [o : Order] {
  o.state not in finals and o.paid = False and o.paid' = True and o.state' = o.state and o.items' = o.items }
pred move [o : Order, from, to : State] {
  o.state = from and o.state' = to and o.paid' = o.paid and o.items' = o.items }

pred step [o : Order, r : Role] {
  (r = Cashier and o.items > 0 and move[o, Draft, Submitted]) or
  (r = Cashier and move[o, Draft, Cancelled]) or
  (r = Kitchen and move[o, Submitted, InOven]) or
  (r = Kitchen and move[o, InOven, Ready]) or
  (r = Cashier and o.paid = True and move[o, Ready, Completed]) or
  (r = Manager and (o.state in Submitted + InOven + Ready or (o.state = Draft and o.paid = True))
     and move[o, o.state, Cancelled])
}

fact traces {
  all o : Order | init[o]
  always all o : Order | addItem[o] or pay[o] or unchanged[o] or (some r : Role | step[o, r])
}

-- INV-5: an order is Completed only if it is paid
assert CompletedIsPaid { always all o : Order | o.state = Completed implies o.paid = True }
-- INV-6: final states never change
assert FinalIsFinal { always all o : Order | o.state in finals implies o.state' = o.state }
-- INV-7: items change only in Draft
assert ItemsFrozenAfterDraft { always all o : Order | o.items' != o.items implies o.state = Draft }
-- The kitchen never gets an empty order
assert NoEmptyKitchenOrder { always all o : Order | o.state in Submitted + InOven + Ready + Completed implies o.items > 0 }

check CompletedIsPaid       for 3 but 5 Int, 1..12 steps
check FinalIsFinal          for 3 but 5 Int, 1..12 steps
check ItemsFrozenAfterDraft for 3 but 5 Int, 1..12 steps
check NoEmptyKitchenOrder   for 3 but 5 Int, 1..12 steps

-- Show one full happy-path run
run HappyPath { some o : Order | eventually o.state = Completed } for 1 Order, 5 Int, 1..8 steps
