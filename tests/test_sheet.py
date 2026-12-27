import json
import subprocess
from pathlib import Path

import pytest
import yaml

from sheet.model import Luck, area, choose, cut, new_orders, place, run

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())


def some(seed, days=3):
    r, out = Luck(seed), []
    for d in range(days):
        out += new_orders(C, r, d, len(out))
    return out


def test_no_piece_overlaps_or_leaves_the_sheet():
    for seed in range(1, 60):
        for s in place(C, some(seed), [1200, 700]):
            for i, p in enumerate(s["parts"]):
                assert p["x"] + p["a"] <= s["length"] and p["y"] + p["b"] <= C["height"]
                for q in s["parts"][:i]:
                    assert p["x"] + p["a"] <= q["x"] or q["x"] + q["a"] <= p["x"] or p["y"] + p["b"] <= q["y"] or q["y"] + q["b"] <= p["y"]


def test_every_piece_is_cut():
    for seed in range(1, 40):
        o = some(seed)
        assert sum(len(s["parts"]) for s in place(C, o, [900])) == sum(x["n"] for x in o)


def test_steel_is_either_a_part_a_leftover_or_scrap():
    for seed in range(1, 60):
        o, shelf = some(seed), [1500, 800]
        sheets, left, bought, waste = cut(C, True, o, shelf)
        before, after = bought + sum(shelf) * 1.5 / 1000, sum(area(s["parts"]) for s in sheets) + sum(left) * 1.5 / 1000 + waste
        if o:
            assert before == pytest.approx(after)


def test_waiting_until_the_last_safe_day_is_never_late():
    assert run(C, "due", days=1500)["late"] == 0
    assert run(C, "both", days=1500)["late"] == 0


def test_an_order_that_is_due_is_always_cut():
    o = [{"id": 0, "n": 1, "a": 300, "b": 200, "due": 4}]
    assert choose(C, "due", o, [], 3) == []
    assert choose(C, "due", o, [], 4) == o


def test_keeping_leftovers_and_waiting_each_save_steel_and_both_save_most():
    w = {p: run(C, p, days=2000)["waste"] for p in C["plans"]}
    assert w["both"] < min(w["keep"], w["due"]) < max(w["keep"], w["due"]) < w["daily"]


def test_web_page_cuts_the_same_sheets():
    js = "import{Luck,newOrders,cut}from'./web/model.js';const c=JSON.parse(process.argv[1]);const o=[];for(let s=1;s<=30;s++){const r=new Luck(s);let q=[];for(let d=0;d<3;d++)q=q.concat(newOrders(c,r,d,q.length));const k=q.length?cut(c,s%2>0,q,[1500,800]):null;o.push(k&&{p:k.sheets.map(x=>x.parts),l:k.shelf,b:k.bought,w:k.waste})}console.log(JSON.stringify(o))"
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(C)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for s, g in enumerate(got, 1):
        o = some(s)
        if o:
            sheets, left, bought, waste = cut(C, s % 2 > 0, o, [1500, 800])
            assert g["p"] == [x["parts"] for x in sheets] and g["l"] == left
            assert (g["b"], g["w"]) == pytest.approx((bought, waste))
