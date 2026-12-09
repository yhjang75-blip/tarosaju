import datetime as dt

from django.shortcuts import render
from django.views.decorators.cache import never_cache

from core.models import SiteSetting

from . import engine as E
from .forms import ConvertForm, ManseForm

DAY_MASTER = {
    0: "큰 나무처럼 곧게 뻗어 나가는 기운",
    1: "풀과 덩굴처럼 유연하게 자리를 넓혀 가는 기운",
    2: "태양처럼 밝고 숨김없이 비추는 기운",
    3: "촛불처럼 따뜻하고 섬세하게 밝히는 기운",
    4: "큰 산처럼 묵직하게 중심을 잡는 기운",
    5: "기름진 땅처럼 품고 길러 내는 기운",
    6: "단단한 바위와 쇠처럼 결단력 있는 기운",
    7: "다듬어진 보석처럼 예리하고 깔끔한 기운",
    8: "큰 강과 바다처럼 넓게 흐르는 기운",
    9: "이슬과 비처럼 조용히 스며드는 기운",
}

GLOSSARY = {
    "ilgan": ("일간", "일주의 천간. 사주의 '나'를 뜻하며, 나머지 글자는 모두 일간과의 관계로 읽습니다."),
    "sipsin": ("십신", "일간과 다른 글자의 관계를 열 가지로 나눈 것. 비견·겁재(나와 같은 기운), 식신·상관(내가 낳는 기운), 편재·정재(내가 다스리는 기운), 편관·정관(나를 다스리는 기운), 편인·정인(나를 돕는 기운)."),
    "jijanggan": ("지장간", "지지(아래 글자) 속에 숨어 있는 천간. 겉으로 드러나지 않는 잠재된 기운을 봅니다."),
    "unseong": ("12운성", "일간의 기운이 각 지지에서 얼마나 힘을 얻는지를 사람의 일생(장생→목욕→관대→건록→제왕→쇠→병→사→묘→절→태→양)에 빗대어 나타낸 것."),
    "gwiin": ("천을귀인", "가장 대표적인 길신. 어려울 때 도와주는 사람과 기회가 찾아오는 기운으로 봅니다. 일간을 기준으로 정해진 두 지지에 붙습니다."),
    "dohwa": ("도화", "사람을 끄는 매력과 인기의 기운."),
    "yeokma": ("역마", "이동·변화·활동의 기운. 이사, 출장, 해외와 인연이 많다고 봅니다."),
    "hwagae": ("화개", "예술·종교·학문처럼 깊이 몰입하는 기운."),
    "yangin": ("양인", "강한 추진력과 승부욕의 기운. 잘 쓰면 큰 힘이 됩니다."),
    "gongmang": ("공망", "비어 있는 자리. 해당 글자의 기운이 약하게 작용한다고 봅니다."),
    "daeun": ("대운", "10년마다 바뀌는 큰 운의 흐름. 월주에서 출발해 성별과 연간에 따라 순행 또는 역행합니다."),
    "seun": ("세운", "해마다 들어오는 운. 그해의 간지입니다."),
    "wolun": ("월운", "달마다 들어오는 운. 절입일을 기준으로 바뀝니다."),
    "ohaeng": ("오행", "목(나무)·화(불)·토(흙)·금(쇠)·수(물). 사주 여덟 글자에 어떤 기운이 많고 적은지 봅니다."),
}


def _char(stem=None, branch=None):
    if stem is not None:
        el = E.ELEMENTS[E.stem_element(stem)]
        return {"hanja": E.STEMS_HANJA[stem], "ko": E.STEMS_KO[stem], "el": el,
                "el_ko": E.ELEMENTS_KO[el], "yin": stem % 2 == 1}
    el = E.ELEMENTS[E.BRANCH_ELEMENT[branch]]
    return {"hanja": E.BRANCHES_HANJA[branch], "ko": E.BRANCHES_KO[branch], "el": el,
            "el_ko": E.ELEMENTS_KO[el], "yin": branch % 2 == 1}


def _luck(lp):
    return {"stem": _char(stem=lp.stem), "branch": _char(branch=lp.branch), "age": lp.age, "year": lp.year,
            "month": lp.month, "stem_god": lp.stem_god, "branch_god": lp.branch_god,
            "gwiin": lp.gwiin, "current": lp.current}


def _present(r: E.Result, data: dict) -> dict:
    pillars = []
    for p in r.pillars:
        pillars.append({
            "label": p.label, "key": p.key,
            "stem": _char(stem=p.stem), "branch": _char(branch=p.branch),
            "stem_god": p.stem_god, "branch_god": p.branch_god,
            "hidden": [_char(stem=s) for s in p.hidden],
            "stage": p.stage, "sinsal": p.sinsal, "gwiin": p.gwiin,
        })
    total = sum(r.elements.values())
    elements = [
        {"key": k, "ko": E.ELEMENTS_KO[k], "hanja": E.ELEMENTS_HANJA[k], "count": v,
         "pct": round(v / total * 100) if total else 0}
        for k, v in r.elements.items()
    ]
    gwiin_names = [E.BRANCHES_KO[b] + "(" + E.BRANCHES_HANJA[b] + ")" for b in r.gwiin_branches]
    gwiin_hits = [p["label"] for p in pillars if p["gwiin"]]
    lunar = data.get("lunar_date")
    b = r.birth
    return {
        "name": data.get("name") or "",
        "gender": "남성" if b.gender == "M" else "여성",
        "solar": data["solar_date"],
        "lunar": lunar,
        "hour_known": b.hour_known,
        "clock": b.clock,
        "local_used": r.local_used,
        "dst_applied": r.dst_applied,
        "correction": r.correction_minutes if b.longitude is not None else None,
        "jasi_mode": b.jasi_mode,
        "zodiac": E.ZODIAC[r.year_branch],
        "year_ko": E.STEMS_KO[r.year_stem] + E.BRANCHES_KO[r.year_branch],
        "day_master": _char(stem=r.day_stem),
        "day_master_text": DAY_MASTER[r.day_stem],
        "pillars": pillars,
        "elements": elements,
        "gwiin_names": gwiin_names,
        "gwiin_year_names": [E.BRANCHES_KO[x] + "(" + E.BRANCHES_HANJA[x] + ")" for x in r.gwiin_year_branches],
        "gwiin_hits": gwiin_hits,
        "gongmang": [E.BRANCHES_KO[x] for x in r.gongmang],
        "daeun_number": r.daeun_number,
        "daeun_forward": r.daeun_forward,
        "daeun": [_luck(x) for x in r.daeun],
        "seun": [_luck(x) for x in r.seun],
        "wolun": [_luck(x) for x in r.wolun],
        "prev_jie": {"name": r.prev_jie.name, "at": r.prev_jie.utc.astimezone(E.SEOUL)},
        "next_jie": {"name": r.next_jie.name, "at": r.next_jie.utc.astimezone(E.SEOUL)},
    }


def _iljin():
    today = dt.datetime.now(E.SEOUL).date()
    idx = E.today_iljin(today)
    return {"date": today, "stem": _char(stem=idx % 10), "branch": _char(branch=idx % 12)}


@never_cache
def manse(request):
    site = SiteSetting.load()
    initial = {
        "correction": site.manse_longitude_correction,
        "jasi_mode": site.manse_jasi_mode,
    }
    result = None
    if request.method == "POST":
        form = ManseForm(request.POST)
        if form.is_valid():
            birth = form.cleaned_data["birth"]
            birth.year_gwiin = site.manse_year_gwiin
            result = _present(E.calculate(birth), form.cleaned_data)
    else:
        form = ManseForm(initial=initial)
    # 개인정보: 입력값은 저장하지 않고 이 응답에서만 사용한다.
    return render(request, "manse/manse.html", {
        "form": form, "r": result, "iljin": _iljin(), "glossary": GLOSSARY,
    })


def convert(request):
    result = None
    form = ConvertForm(request.GET or None)
    if request.GET and form.is_valid():
        d = form.cleaned_data
        idx = E.day_ganzhi(d["solar"])
        result = {
            "solar": d["solar"], "lunar": d["lunar"],
            "iljin": E.STEMS_KO[idx % 10] + E.BRANCHES_KO[idx % 12],
            "iljin_hanja": E.STEMS_HANJA[idx % 10] + E.BRANCHES_HANJA[idx % 12],
        }
    return render(request, "manse/convert.html", {"form": form, "r": result, "iljin": _iljin()})
