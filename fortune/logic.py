"""오늘의 운세 계산과 꿈 검색."""

from __future__ import annotations

import datetime as dt
import hashlib
import re

from manse import engine as E

from .models import DreamEntry, FortuneMessage

# 지지 육합 짝
YUKHAP = {0: 1, 1: 0, 2: 11, 11: 2, 3: 10, 10: 3, 4: 9, 9: 4, 5: 8, 8: 5, 6: 7, 7: 6}

TEN_GOD_TITLE = {
    "비견": "함께 가는 날",
    "겁재": "추진력과 지출을 함께 보는 날",
    "식신": "여유와 표현의 날",
    "상관": "재치가 빛나는 날",
    "편재": "활발하게 움직이는 날",
    "정재": "차곡차곡 쌓는 날",
    "편관": "책임감이 커지는 날",
    "정관": "신뢰를 얻는 날",
    "편인": "직감이 깨어나는 날",
    "정인": "도움이 들어오는 날",
}

ELEMENT_COLOR = {
    "wood": ("초록색", "#2f8a57"),
    "fire": ("빨간색", "#c2453b"),
    "earth": ("노란색", "#d4a72c"),
    "metal": ("흰색", "#e4e4ec"),
    "water": ("남색", "#2b3a75"),
}
ELEMENT_NUMBERS = {"wood": (3, 8), "fire": (2, 7), "earth": (5, 10), "metal": (4, 9), "water": (1, 6)}
ELEMENT_DIRECTION = {"wood": "동쪽", "fire": "남쪽", "earth": "가까운 곳", "metal": "서쪽", "water": "북쪽"}


def _pick(seq, *seed_parts):
    if not seq:
        return None
    h = hashlib.sha256("|".join(str(p) for p in seed_parts).encode()).digest()
    return seq[int.from_bytes(h[:4], "big") % len(seq)]


def _texts(kind: str, period: str) -> list[str]:
    return list(
        FortuneMessage.objects.filter(kind=kind, period=period, is_active=True)
        .order_by("id").values_list("text", flat=True)
    )


def daily_fortune(birth: dt.date, today: dt.date | None = None) -> dict:
    today = today or dt.datetime.now(E.SEOUL).date()
    r = E.calculate(E.BirthInput(dt.datetime.combine(birth, dt.time(12)), "F", hour_known=False, longitude=None),
                    today=today)
    day_stem, day_branch = r.day_stem, r.pillars[0].branch

    t_idx = E.day_ganzhi(today)
    t_stem, t_branch = t_idx % 10, t_idx % 12
    today_god = E.ten_god(day_stem, t_stem)

    month = next(w for w in r.wolun if w.current)
    month_god = E.ten_god(day_stem, month.stem)

    seed = (birth.isoformat(), today.isoformat())
    today_text = _pick(_texts(today_god, "today"), *seed, "today")
    extra = None
    if YUKHAP[day_branch] == t_branch:
        extra = _pick(_texts("hap", "today"), *seed, "hap")
    elif (day_branch - t_branch) % 12 == 6:
        extra = _pick(_texts("chung", "today"), *seed, "chung")
    month_text = _pick(_texts(month_god, "month"), birth.isoformat(), today.strftime("%Y-%m"), "month")

    # 행운의 기운: 일간을 생해 주는 오행(인성)
    support = E.ELEMENTS[(E.stem_element(day_stem) - 1) % 5]
    color_name, color_hex = ELEMENT_COLOR[support]
    number = _pick(ELEMENT_NUMBERS[support], *seed, "num")

    el = E.ELEMENTS[E.stem_element(day_stem)]
    return {
        "today": today,
        "zodiac": E.ZODIAC[r.year_branch],
        "year_ko": E.STEMS_KO[r.year_stem] + E.BRANCHES_KO[r.year_branch],
        "day_master_ko": E.STEMS_KO[day_stem] + E.ELEMENTS_KO[el],
        "day_master_hanja": E.STEMS_HANJA[day_stem],
        "day_master_el": el,
        "today_gz_ko": E.STEMS_KO[t_stem] + E.BRANCHES_KO[t_branch],
        "today_gz_hanja": E.STEMS_HANJA[t_stem] + E.BRANCHES_HANJA[t_branch],
        "today_god": today_god,
        "today_title": TEN_GOD_TITLE[today_god],
        "today_text": today_text,
        "extra_text": extra,
        "month_label": f"{month.month}월",
        "month_god": month_god,
        "month_text": month_text,
        "lucky_color": color_name,
        "lucky_color_hex": color_hex,
        "lucky_number": number,
        "lucky_direction": ELEMENT_DIRECTION[support],
    }


# ---------------------------------------------------------------- 꿈 검색
_STRIP = re.compile(r"(꿈을?\s*꿨?어요?|꿈을?\s*꾸었|꿈을?|꿈|해몽|풀이|에\s*대한|[?!.,~])")


def normalize(q: str) -> str:
    q = _STRIP.sub(" ", q or "")
    return re.sub(r"\s+", " ", q).strip()


def search_dreams(query: str, category: str | None = None, limit: int = 20) -> list[DreamEntry]:
    qs = DreamEntry.objects.filter(is_published=True)
    if category:
        qs = qs.filter(category=category)
    q = normalize(query)
    if not q:
        return list(qs.order_by("keyword")) if category else []
    q_compact = q.replace(" ", "")
    tokens = [t for t in q.split(" ") if len(t) >= 1]

    scored = []
    for d in qs:
        names = [d.keyword] + d.alias_list()
        compact = [n.replace(" ", "") for n in names]
        score = 0
        if q_compact in compact:
            score = 100
        elif any(n and n in q_compact for n in compact):
            # 질문 문장 안에 꿈 이름이 들어 있다 (예: "큰 뱀이 나를 무는" → 뱀)
            score = 60 + max(len(n) for n in compact if n in q_compact)
        elif any(q_compact in n for n in compact):
            score = 50
        else:
            hits = sum(1 for t in tokens if len(t) >= 2 and (t in d.meaning or any(t in n for n in names)))
            score = hits * 10
        if score:
            scored.append((score, d))
    scored.sort(key=lambda x: (-x[0], x[1].keyword))
    if scored and scored[0][0] >= 50:
        # 이름이 직접 맞은 꿈이 있으면 글자만 겹친 결과는 뺀다
        floor = 60 if scored[0][0] >= 100 else 50
        scored = [x for x in scored if x[0] >= floor]
    return [d for _, d in scored[:limit]]
