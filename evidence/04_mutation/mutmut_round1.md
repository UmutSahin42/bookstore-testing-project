# mutmut cross-check — round 1

mutmut 3.10.0 ran against the full 117-test suite on baseline `8785568`. The tool ran in a separate Python environment with the project dependencies.

| Total | Killed | Survived | No tests | Timeout | Suspicious | Skipped | Check errors |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 122 | 99 | 23 | 0 | 0 | 0 | 0 | 0 |

The status counts are recorded in [the all-results listing](mutmut_all_results.txt) and [the console tail](mutmut_run_tail.txt). Each survivor was inspected with `mutmut show <name>`. The fraction killed was 81.1%.

| Mutant name | Function | Change | Group | Note |
| --- | --- | --- | --- | --- |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_5` | `Bookstore.place` | `raise ValueError('duplicate order')` → `raise ValueError(None)` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_6` | `Bookstore.place` | `raise ValueError('duplicate order')` → `raise ValueError('XXduplicate orderXX')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_7` | `Bookstore.place` | `raise ValueError('duplicate order')` → `raise ValueError('DUPLICATE ORDER')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_15` | `Bookstore.place` | `raise ValueError('invalid order')` → `raise ValueError(None)` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_16` | `Bookstore.place` | `raise ValueError('invalid order')` → `raise ValueError('XXinvalid orderXX')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_17` | `Bookstore.place` | `raise ValueError('invalid order')` → `raise ValueError('INVALID ORDER')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_19` | `Bookstore.place` | `raise ValueError('insufficient stock')` → `raise ValueError(None)` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_20` | `Bookstore.place` | `raise ValueError('insufficient stock')` → `raise ValueError('XXinsufficient stockXX')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_21` | `Bookstore.place` | `raise ValueError('insufficient stock')` → `raise ValueError('INSUFFICIENT STOCK')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_25` | `Bookstore.place` | `total = order_total(quantity * unit_price, premium, coupon, express)` → `total = order_total(quantity * unit_price, premium, None, express)` | Genuine missing test | Non-premium order for one item at 5,000 cents with `coupon=True` and the other flags false. Returned and stored total changes from 5,750 to 6,000 cents. |
| `bookstore.orders.xǁBookstoreǁplace__mutmut_26` | `Bookstore.place` | `total = order_total(quantity * unit_price, premium, coupon, express)` → `total = order_total(quantity * unit_price, premium, coupon, None)` | Genuine missing test | Non-premium order for one item at 5,000 cents with `express=True` and the other flags false. Returned and stored total changes from 6,500 to 6,000 cents. |
| `bookstore.orders.xǁBookstoreǁship__mutmut_7` | `Bookstore.ship` | `raise ValueError('invalid transition')` → `raise ValueError(None)` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁship__mutmut_8` | `Bookstore.ship` | `raise ValueError('invalid transition')` → `raise ValueError('XXinvalid transitionXX')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁship__mutmut_9` | `Bookstore.ship` | `raise ValueError('invalid transition')` → `raise ValueError('INVALID TRANSITION')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁcancel__mutmut_7` | `Bookstore.cancel` | `raise ValueError('invalid transition')` → `raise ValueError(None)` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁcancel__mutmut_8` | `Bookstore.cancel` | `raise ValueError('invalid transition')` → `raise ValueError('XXinvalid transitionXX')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.orders.xǁBookstoreǁcancel__mutmut_9` | `Bookstore.cancel` | `raise ValueError('invalid transition')` → `raise ValueError('INVALID TRANSITION')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.pricing.x_discount_rate__mutmut_3` | `discount_rate` | `raise ValueError('negative subtotal')` → `raise ValueError(None)` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.pricing.x_discount_rate__mutmut_4` | `discount_rate` | `raise ValueError('negative subtotal')` → `raise ValueError('XXnegative subtotalXX')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.pricing.x_discount_rate__mutmut_5` | `discount_rate` | `raise ValueError('negative subtotal')` → `raise ValueError('NEGATIVE SUBTOTAL')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.pricing.x_shipping_fee__mutmut_3` | `shipping_fee` | `raise ValueError('negative subtotal')` → `raise ValueError(None)` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.pricing.x_shipping_fee__mutmut_4` | `shipping_fee` | `raise ValueError('negative subtotal')` → `raise ValueError('XXnegative subtotalXX')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |
| `bookstore.pricing.x_shipping_fee__mutmut_5` | `shipping_fee` | `raise ValueError('negative subtotal')` → `raise ValueError('NEGATIVE SUBTOTAL')` | Error-message text changed | The oracle checks the exception type and specifies no message text. |

## Survivor groups

- Error-message text changed — 21
- Default argument value changed — 0
- Genuine missing test — 2
- Possibly equivalent — 0

The two flag-forwarding differences were reproduced independently with valid boolean flags, integer cents, and a stocked SKU. Add both scenarios to the round 2 test design. The exception-message changes remain recorded as survivors.
