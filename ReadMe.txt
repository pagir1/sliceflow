Bhansa (formerly SliceFlow)
Touch-Friendly Point of Sale System for a Pizza Restaurant
COSC 512 Software Engineering and Formal Methods, Morgan State University
Author: Pawan Giri (individual project)

Live demo:    https://sliceflow.onrender.com
Source code:  https://github.com/pagir1/sliceflow

======================================================================
1. LIVE DEMO (no installation)
======================================================================
Open https://sliceflow.onrender.com/login in Chrome or Edge.

- The app runs on Render's free plan. If nobody used it in the last
  15 minutes, the first page can take up to about a minute to load.
- The free plan does not keep data: after a restart or a quiet period
  the app starts again with a fresh menu and no orders.
- The online staff PINs are private and are given with the Canvas
  submission, not in this file.
- Customers can scan the QR code with any phone; it opens the order
  tracker over https.

======================================================================
2. RUN ON YOUR OWN COMPUTER
======================================================================
You need Python 3.12 or newer (tested with 3.13) and Chrome or Edge.
The pages load Tailwind CSS and HTMX from a CDN, so stay online.

Open PowerShell in the project folder (the one with main.py) and run:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    $env:BHANSA_DEV = "1"
    uvicorn main:app --reload

Then open http://127.0.0.1:8000

If PowerShell says running scripts is disabled, run this once:
    Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

BHANSA_DEV = "1" is development mode. Without it the app refuses to
start unless a private secret (BHANSA_SECRET) and private PINs are set;
see README.md for real use and for deploying to Render.

The first start creates the database file sliceflow.db with a demo menu
and staff. To start again with no orders: stop the server (Ctrl+C),
delete sliceflow.db, and start it again.

Demo staff (development mode only): choose the name, type the PIN.
    Sita   - Cashier  - 1111
    Ram    - Kitchen  - 2222
    Pawan  - Manager  - 9999   (the manager can open every screen)

Screens:
    /           Cashier: pizza builder, ticket, payment, pickup
    /kitchen    Kitchen display
    /board      Customer TV board (no login)
    /manager    Manager: daily sales, paid-but-unsent orders, void, menu
    /track/...  Customer order tracker (opened from the QR code)

======================================================================
3. QUICK DEMO (about 5 minutes)
======================================================================
Tip: open /kitchen and /board in separate windows next to the cashier.

 1. Log in as the cashier (Sita).
 2. Tap Large. Tap "L" for Pepperoni and "R" for Mushroom. The pizza
    picture and the price change after every tap. Tap "Add pizza to order".
 3. Tap Coke. The ticket shows subtotal, 6% tax, and total.
 4. Tap a quick-cash button (for example $50). The change is shown.
 5. Tap "Send to kitchen". A QR code appears. Scan it with a phone (live
    demo) or click "Open tracker".
 6. Log out and log in as the kitchen (Ram). On /kitchen tap
    "Start cooking", then "Mark ready". The tracker and /board update
    by themselves.
 7. Log back in as the cashier. In "Ready for pickup" tap "Hand over".
    An unpaid order cannot be handed over: try "Send to kitchen, pay later".
 8. Log in as the manager (Pawan) and open /manager: daily sales report,
    void an open order with a reason, change a price, or hide an item.
    Hidden items disappear from the cashier screen.
 9. Security: log in as the kitchen and open /manager; the server refuses.
    Five wrong PINs lock an account for 60 seconds. A cashier cannot log
    out while their order is paid but not yet sent to the kitchen.

======================================================================
4. RUN THE TESTS
======================================================================
    python -m pytest -q

Expected: 261 passed. They include:
  tests/test_properties.py   Hypothesis property tests, 1,000 random cases
                             each, for the money invariants INV-1 to INV-4
  tests/test_state_model.py  exhaustive model check of the order state
                             machine (INV-5, INV-6, INV-7)
GitHub Actions runs the same tests on every push
(.github/workflows/tests.yml).

The Alloy model is docs/order_state.als. Open it in Alloy Analyzer 6
(https://alloytools.org) and use Execute to run its checks.

======================================================================
5. PROJECT STRUCTURE
======================================================================
  main.py              FastAPI app and routes, grouped by staff role
  config.py            settings from environment variables
  core/pricing.py      prices, half toppings, tax (all money in cents)
  core/order_state.py  order state machine (transition table and guards)
  core/payment.py      typed cash amounts, change, quick-cash buttons
  cart.py, pizza.py    order lines (price snapshot) and pizza drawing
  checkout.py          payment and send to kitchen
  kitchen.py           kitchen board and wait timers
  display.py           customer TV board
  tracking.py          signed tracking links and QR codes
  auth.py              PIN hashing (bcrypt) and lockout
  manager.py           daily report, void, menu editing
  models.py, db.py     database tables (SQLite via SQLModel)
  seed.py              demo menu and staff
  render.yaml          deployment settings for Render
  templates/           HTML pages (Jinja2 + HTMX + Tailwind)
  tests/               automated tests (pytest, Hypothesis)
  docs/                Alloy model

Data: all menu items, prices, staff, and orders are sample data created
by seed.py or during the demo. No real customer or card data is used.
Card payment is simulated.
