# Cut or wait?

> **A small order fills only a part of a steel sheet. Cut it today, or wait for more?** Do both: wait until the last safe day, and keep clean leftovers. That cut the scrap from 73% to 30%. If nobody can wait, a rack for leftovers alone saves as much steel as waiting almost two days.

**[Run the week](https://harshpaswanpro.github.io/cut-or-wait/)**

[![A yellow laser machine cuts parts out of a steel sheet in an old brick hall](assets/hall.jpg)](https://harshpaswanpro.github.io/cut-or-wait/)

**You run a laser shop for six days.** Chalk lines on the sheet show how the waiting orders fit. Every day you cut or wait. Then you play the same week again with a rack for leftovers.

## Why I made it

I read that [Five Lasercut in Pithampur cuts parts from hard, wear-resistant steel](https://fivelasercut.com/) and names fast delivery as one of its strengths. Fast delivery and full sheets pull in opposite directions, and I wanted to see how much one costs the other. I do not know how they plan, and nothing here describes their shop.

## What it found

8,000 simulated days with about one new order a day for one thickness of steel.

![Steel that goes to scrap for four plans, and how it changes with the number of orders](assets/plans.png)

| Plan | Scrap | An order waits | Late orders | Cost of one order |
|---|---|---|---|---|
| Cut every day | 73% | 0 days | 0% | ₹20,400 |
| Wait for a full sheet | 33% | 2.3 days | 11% | ₹4,200 |
| Wait until the last safe day | 38% | 1.8 days | 0% | ₹4,600 |
| Cut every day and keep leftovers | 38% | 0 days | 0% | ₹4,900 |
| **Wait, and keep leftovers** | **30%** | 1.5 days | 0% | **₹3,400** |

- **A rack buys speed.** It saves as much steel as waiting, and nobody waits.
- **The rack can be small.** Two places did as well as eight.
- **It matters most for rare steel.** With one order every two days, the rack beats waiting clearly. With four orders a day both are almost equal.

My first version of the waiting plans also cut a second, nearly empty sheet, which made the rack look much better than it is. I fixed that before I compared them.

## How it works

- `src/sheet/model.py` packs rectangles in columns from the left, long parts first. So the steel that is left is one clean piece and not many strips.
- Each plan decides every day which orders to cut. All plans get the same orders.
- One test checks that no parts overlap. Another checks that all steel ends up as a part, a leftover or scrap.
- `web/` runs the same packing in the browser. A test checks that it matches Python.

```
pip install -e ".[dev]"
python -m sheet      # writes reports/, assets/plans.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

Orders, prices and dates are my guesses. Parts are rectangles, and real nesting programs turn and mix shapes, so they waste far less in every plan. Leftovers also need a label and a list, or nobody finds them again. The first real step would be to run last month's orders for one thickness through all five plans.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
