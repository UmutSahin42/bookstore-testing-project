# Phase A – Systematic test design

Oracle: section 4 of the project brief ("Authoritative functional requirements").
The supplied implementation is **not** used as the oracle.

Requirement IDs used throughout the tests (`@pytest.mark.req(...)`):

| ID | Requirement |
|---|---|
| P1 | Negative subtotal raises `ValueError`; zero is a valid subtotal |
| P2 | Premium: 15 % if subtotal ≥ 10,000 else 10 %; non-premium: 5 % with coupon else 0 %; no stacking |
| P3 | Free shipping if subtotal ≥ 15,000; otherwise premium 500, non-premium express 1,500, other 1,000 |
| P4 | Total = subtotal − ⌊discount⌋ + shipping; shipping uses the *original* subtotal |
| O1 | New order needs unique ID, existing SKU, quantity > 0, unit price > 0, sufficient stock (equal allowed); invalid → `ValueError`, no change |
| O2 | Successful order: stock −= quantity, total stored, status `PLACED` |
| O3 | Only `PLACED` orders can be shipped/cancelled; ship keeps stock; cancel restores stock exactly once |
| O4 | `SHIPPED`/`CANCELLED` are terminal; invalid transition → `ValueError`, no change; unknown ID → `KeyError` |

Scope (from the brief): flags are `bool`, quantities/prices are `int`, IDs/SKUs are `str`,
initial stock is a non-negative `int`. Other input types are out of scope and not tested.

---

## 1. Equivalence partitions and boundary values

### 1.1 Subtotal (discount, P1/P2)

| Partition | Range | Valid? | Representative | Boundary values tested |
|---|---|---|---|---|
| EP-D1 | subtotal < 0 | invalid | −10,000 | −1 |
| EP-D2 | 0 ≤ subtotal < 10,000 | valid | 5,000 | 0, 1, 9,999 |
| EP-D3 | subtotal ≥ 10,000 | valid | 20,000 | 10,000, 10,001 |

The 10,000 threshold only changes the result for premium customers.

### 1.2 Subtotal (shipping, P1/P3)

| Partition | Range | Valid? | Representative | Boundary values tested |
|---|---|---|---|---|
| EP-S1 | subtotal < 0 | invalid | −15,000 | −1 |
| EP-S2 | 0 ≤ subtotal < 15,000 | valid | 5,000 | 0, 1, 14,999 |
| EP-S3 | subtotal ≥ 15,000 | valid | 16,000 | 15,000, 15,001 |

### 1.3 Discount rounding (P4)

| Partition | Example | Expected discount |
|---|---|---|
| exact cents | 5,000 × 5 % | 250 |
| fractional cents (< 1 cent total) | 19 × 5 % = 0.95 | 0 |
| fractional cents | 999 × 5 % = 49.95 | 49 |
| fractional cents | 10,001 × 15 % = 1,500.15 | 1,500 |

### 1.4 Quantity (O1/O2), with available stock S = 10

| Partition | Range | Valid? | Boundary values tested |
|---|---|---|---|
| EP-Q1 | quantity ≤ 0 | invalid | −5, −1, 0 |
| EP-Q2 | 1 ≤ quantity ≤ S | valid | 1, 9, 10 (= S) |
| EP-Q3 | quantity > S | invalid | 11, 100 |

Additional stock cases: SKU with stock 1 (quantity 1 valid, 2 invalid), SKU with stock 0 (quantity 1 invalid).

### 1.5 Unit price (O1)

| Partition | Range | Valid? | Boundary values tested |
|---|---|---|---|
| EP-U1 | unit price ≤ 0 | invalid | −2,000, −1, 0 |
| EP-U2 | unit price ≥ 1 | valid | 1, 100, 2,000 |

### 1.6 SKU and order ID (O1)

| Partition | Valid? | Test |
|---|---|---|
| SKU in inventory | valid | "A" |
| SKU not in inventory | invalid | "NOPE" |
| new order ID | valid | "O1" |
| order ID already used (PLACED / SHIPPED / CANCELLED) | invalid | "O1" again |

---

## 2. Discount decision tables (P2)

Conditions: C1 = subtotal ≥ 10,000, C2 = premium, C3 = coupon.
Negative subtotals are handled separately (P1 → `ValueError`, tested for all four flag combinations).

### 2.1 Complete table (2³ = 8 rules)

| Rule | DR1 | DR2 | DR3 | DR4 | DR5 | DR6 | DR7 | DR8 |
|---|---|---|---|---|---|---|---|---|
| C1 subtotal ≥ 10,000 | T | T | T | T | F | F | F | F |
| C2 premium | T | T | F | F | T | T | F | F |
| C3 coupon | T | F | T | F | T | F | T | F |
| **Rate %** | 15 | 15 | 5 | 0 | 10 | 10 | 5 | 0 |

### 2.2 Reduced table

| Rule | R-D1 | R-D2 | R-D3 | R-D4 |
|---|---|---|---|---|
| C1 subtotal ≥ 10,000 | T | F | – | – |
| C2 premium | T | T | F | F |
| C3 coupon | – | – | T | F |
| **Rate %** | 15 | 10 | 5 | 0 |
| Merges | DR1, DR2 | DR5, DR6 | DR3, DR7 | DR4, DR8 |

Justification ("–" = don't care):
* R-D1/R-D2: when the customer is premium, the coupon is ignored ("premium and coupon discounts do not stack"), so DR1 ≡ DR2 and DR5 ≡ DR6.
* R-D3/R-D4: the 10,000 threshold only applies to premium customers, so for non-premium customers C1 is irrelevant: DR3 ≡ DR7 and DR4 ≡ DR8.
* Tests implement **all 8 complete rules** (`test_discount_complete_decision_table[DR1..DR8]`), so every reduced rule is covered by at least two concrete cases, using boundary values 9,999 and 10,000 for C1.

---

## 3. Shipping decision tables (P3)

Conditions: C1 = subtotal ≥ 15,000, C2 = premium, C3 = express.
Negative subtotals handled separately (P1).

### 3.1 Complete table

| Rule | SR1 | SR2 | SR3 | SR4 | SR5 | SR6 | SR7 | SR8 |
|---|---|---|---|---|---|---|---|---|
| C1 subtotal ≥ 15,000 | T | T | T | T | F | F | F | F |
| C2 premium | T | T | F | F | T | T | F | F |
| C3 express | T | F | T | F | T | F | T | F |
| **Fee (cents)** | 0 | 0 | 0 | 0 | 500 | 500 | 1,500 | 1,000 |

### 3.2 Reduced table

| Rule | R-S1 | R-S2 | R-S3 | R-S4 |
|---|---|---|---|---|
| C1 subtotal ≥ 15,000 | T | F | F | F |
| C2 premium | – | T | F | F |
| C3 express | – | – | T | F |
| **Fee** | 0 | 500 | 1,500 | 1,000 |
| Merges | SR1–SR4 | SR5, SR6 | SR7 | SR8 |

Justification:
* R-S1: above the threshold shipping is free whatever the customer type or shipping option.
* R-S2: below the threshold a premium customer always pays 500; the express surcharge is defined only for non-premium customers ("non-premium express shipping costs 1,500").

---

## 4. Order lifecycle state-transition table (O1–O4)

States: **NONE** (order ID unknown), **PLACED**, **SHIPPED**, **CANCELLED** (terminal states in bold italics below).

### 4.1 State diagram (text)

```
NONE --place(valid)--> PLACED --ship--> SHIPPED   (terminal)
                         |
                         +----cancel--> CANCELLED (terminal, stock restored)
```

### 4.2 Full state × event table

| ID | Current state | Event | Expected next state | Expected effect / error | Test |
|---|---|---|---|---|---|
| T0 | NONE | place (valid) | PLACED | stock −= qty, total stored | `test_orders_place.py` |
| T0x | NONE | place (invalid) | NONE | `ValueError`, no change | `test_orders_place.py` |
| T1 | PLACED | ship | SHIPPED | stock unchanged | `test_T1_...` |
| T2 | PLACED | cancel | CANCELLED | stock += qty | `test_T2_...` |
| T3 | SHIPPED | ship | SHIPPED | `ValueError`, no change | `test_T3_...` |
| T4 | SHIPPED | cancel | SHIPPED | `ValueError`, no change (stock **not** restored) | `test_T4_...` |
| T5 | CANCELLED | ship | CANCELLED | `ValueError`, no change | `test_T5_...` |
| T6 | CANCELLED | cancel | CANCELLED | `ValueError`, stock restored only once | `test_T6_...` |
| T7 | NONE | ship / cancel | NONE | `KeyError`, no change | `test_T7_...` |
| T8 | PLACED / SHIPPED / CANCELLED | place (same ID) | unchanged | `ValueError` (duplicate ID), no change | `test_T8_...` |

Valid transitions: T0, T1, T2. All other cells are invalid transitions and are tested
for both the exception and the absence of side effects (state snapshot before == after).

---

## 5. Test implementation rules

* Fresh objects only: the `shop` fixture creates a new `Bookstore` per test; lifecycle
  fixtures (`placed`, `shipped`, `cancelled`) are built on top of it.
* Every invalid-input test uses `pytest.raises` **and** compares a deep snapshot of
  `stock` and `orders` taken before the call.
* Each test carries `@pytest.mark.req(...)`; `docs/traceability.md` is generated from
  these markers (`python -m pytest --collect-only -q -p tools.traceability`).
* `tests/test_starter.py` is kept unchanged.
