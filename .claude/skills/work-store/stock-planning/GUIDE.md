> From [affaan-m/ECC](https://github.com/affaan-m/ECC) `inventory-demand-planning` (229a81a, 2027-01-01; its page says
> Apache-2.0, `LICENSE-APACHE.txt`). Changed by us: written for one shop instead of a chain, shortened. Found on the way:
> - It says going from 95 % to 99 % nearly doubles safety stock. It is about 40 % more (z 1.65 → 2.33).
> - It sets a «fill rate» with these z values. They give the chance of not running out in one cycle, not the share of
>   demand met.
> - Its figures for sale lifts come from big retail. Use the shop's own past first.

# Stock planning

Count each **variant** (size, colour). When one variant sells too little to judge, plan the product and split by the share
each size usually takes.

## When to order

- **What counts:** on the shelf + already ordered − promised to customers. Never the shelf alone: it orders twice.
- **Reorder point** = average daily sales × days until delivery + safety stock.
- **Safety stock** = z × daily spread (standard deviation) × √(delivery days + days between looks).
  If delivery time itself swings: z × √((delivery + looks) × spread² + average² × delivery spread²).
  z: 1.28 ≈ 90 %, 1.65 ≈ 95 %, 2.33 ≈ 99 % chance of not running out in a cycle.
- Round to what the supplier sells (cartons, minimum order). Over the minimum? Compare the cost of holding with another
  supplier, or fill the order with other goods of the same one.
- Many days with zero sales: averages and spreads mislead. Keep a plain minimum by hand and watch it.

## Where to look closely

| | Steady sales | Jumpy sales |
|---|---|---|
| **Earns much** (top fifth, about 80 % of margin) | order by rule, little spare | look every time |
| **Earns little** | order rarely, by rule | stop buying or buy only when asked |

Rank by margin, not by sales money. Jumpy: spread larger than the average.

## A sale

Estimate from the shop's own earlier sales of the same kind; none → guess low and keep something spare. Goods close to the
one on sale will sell less. Customers buy ahead: plan quieter weeks after it. Take sale weeks out before averaging normal
demand.

## Seasons

Buy part first (about two thirds), the rest on how the first weeks sell. Behind plan at mid-season: a small price cut early
beats a large one late. Fix an end date, after which leftovers go out.
**Ramadan and the two Eids move about 11 days earlier each year:** compare «weeks before Eid», not calendar weeks.

## What does not move

More than half a year of stock at today's pace, falling sales, no promise to keep it: cut the price for four weeks, then
cut again or clear. The money tied up is what it costs.

## When the numbers lie

- The system says there is stock and the shelf is empty (or the other way): count those items before planning anything.
- A sudden viral week: sell what is there; do not order as if it will last. Raise the plan only if it holds about a month.
- A new item: borrow the history of the most similar ones, order small, look weekly for two months.
- Measure the forecast: total of |forecast − sold| / total sold, and whether it is mostly too high or too low.
