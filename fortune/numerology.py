"""수비학(Numerology) 계산.

생년월일의 숫자를 한 자리가 될 때까지 더해 생명수(라이프 패스 넘버)를 구한다.
11·22·33은 마스터 넘버라서 더 줄이지 않는다.
월·일·년을 각각 줄인 뒤 더하는 방식(가장 널리 쓰는 방식)을 쓴다.
"""

from __future__ import annotations

import datetime as dt

from manse import engine as E

from .models import NumerologyNumber
from .numerology_seed import NUMBERS

MASTER = (11, 22, 33)


def digit_sum(n: int) -> int:
    return sum(int(c) for c in str(abs(n)))


def reduce(n: int, keep_master: bool = True) -> int:
    while n > 9 and not (keep_master and n in MASTER):
        n = digit_sum(n)
    return n


def life_path(birth: dt.date) -> int:
    return reduce(reduce(birth.month) + reduce(birth.day) + reduce(birth.year))


def birthday_number(birth: dt.date) -> int:
    return reduce(birth.day)


def personal_year(birth: dt.date, year: int) -> int:
    return reduce(reduce(birth.month) + reduce(birth.day) + reduce(year), keep_master=False)


def _steps(birth: dt.date) -> str:
    """계산 과정을 보여 주는 문장. 예: 5 + 5 + 1(1990→19→10→1) = 11"""
    def trail(n):
        seq = [n]
        while seq[-1] > 9 and seq[-1] not in MASTER:
            seq.append(digit_sum(seq[-1]))
        return "→".join(str(x) for x in seq)

    parts = [reduce(birth.month), reduce(birth.day), reduce(birth.year)]
    total = sum(parts)
    labels = [f"월 {trail(birth.month)}", f"일 {trail(birth.day)}", f"년 {trail(birth.year)}"]
    result = trail(total)
    return f"{' + '.join(labels)}  =  {result}"


def _meanings() -> dict[int, dict]:
    seed = {
        n: dict(number=n, title=t, keywords=k, meaning=m, advice=a, year_text=y)
        for n, t, k, m, a, y in NUMBERS
    }
    for row in NumerologyNumber.objects.all().values():
        seed[row["number"]] = row
    return seed


def reading(birth: dt.date, today: dt.date | None = None) -> dict:
    today = today or dt.datetime.now(E.SEOUL).date()
    table = _meanings()
    lp, bd, py = life_path(birth), birthday_number(birth), personal_year(birth, today.year)
    return {
        "birth": birth,
        "year": today.year,
        "life_path": table[lp],
        "life_path_steps": _steps(birth),
        "birthday": table[bd],
        "personal_year": table[py],
        "is_master": lp in MASTER,
    }
