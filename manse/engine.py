"""
만세력 계산 엔진. Django와 무관한 순수 계산 모듈이다.

계산 순서
1. 태어난 '시계 시각'을 시간대(서머타임·표준시 변경 이력 포함)로 UTC 순간으로 바꾼다.
2. 연주·월주: 그 UTC 순간이 어떤 절입(節入) 시각을 지났는지로 정한다. (입춘 기준 연도, 12절 기준 월)
3. 일주·시주: 그 지역의 시각(경도 보정을 켜면 지방평균시)으로 정한다.
4. 십신, 지장간, 12운성, 오행, 신살, 대운, 세운, 월운을 계산한다.

절기 시각은 lunar_python(베이징 시각, 초 단위)에서 가져와 UTC로 바꿔 쓴다.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from functools import lru_cache
from zoneinfo import ZoneInfo

from lunar_python import Lunar

UTC = dt.timezone.utc
SEOUL = ZoneInfo("Asia/Seoul")
BEIJING = dt.timezone(dt.timedelta(hours=8))

MIN_YEAR, MAX_YEAR = 1900, 2100

# ---------------------------------------------------------------- 기본 글자
STEMS_HANJA = "甲乙丙丁戊己庚辛壬癸"
STEMS_KO = "갑을병정무기경신임계"
BRANCHES_HANJA = "子丑寅卯辰巳午未申酉戌亥"
BRANCHES_KO = "자축인묘진사오미신유술해"
ZODIAC = ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"]

ELEMENTS = ["wood", "fire", "earth", "metal", "water"]
ELEMENTS_KO = {"wood": "목", "fire": "화", "earth": "토", "metal": "금", "water": "수"}
ELEMENTS_HANJA = {"wood": "木", "fire": "火", "earth": "土", "metal": "金", "water": "水"}

# 지지의 오행 (子水 丑土 寅木 卯木 辰土 巳火 午火 未土 申金 酉金 戌土 亥水)
BRANCH_ELEMENT = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]

# 지장간 (여기, 중기, 정기). 마지막이 정기(본기).
HIDDEN_STEMS = [
    [8, 9],        # 子: 壬 癸
    [9, 7, 5],     # 丑: 癸 辛 己
    [4, 2, 0],     # 寅: 戊 丙 甲
    [0, 1],        # 卯: 甲 乙
    [1, 9, 4],     # 辰: 乙 癸 戊
    [4, 6, 2],     # 巳: 戊 庚 丙
    [2, 5, 3],     # 午: 丙 己 丁
    [3, 1, 5],     # 未: 丁 乙 己
    [4, 8, 6],     # 申: 戊 壬 庚
    [6, 7],        # 酉: 庚 辛
    [7, 3, 4],     # 戌: 辛 丁 戊
    [4, 0, 8],     # 亥: 戊 甲 壬
]

TEN_GODS = [("비견", "겁재"), ("식신", "상관"), ("편재", "정재"), ("편관", "정관"), ("편인", "정인")]

TWELVE_STAGES = ["장생", "목욕", "관대", "건록", "제왕", "쇠", "병", "사", "묘", "절", "태", "양"]
# 천간별 장생 지지. 양간은 순행, 음간은 역행.
CHANGSAENG = [11, 6, 2, 9, 2, 9, 5, 0, 8, 3]

# 천을귀인 (일간 또는 연간 기준)
CHEONEUL = {
    0: (1, 7), 4: (1, 7), 6: (1, 7),   # 甲戊庚 → 丑未
    1: (0, 8), 5: (0, 8),              # 乙己 → 子申
    2: (11, 9), 3: (11, 9),            # 丙丁 → 亥酉
    7: (2, 6),                         # 辛 → 寅午
    8: (5, 3), 9: (5, 3),              # 壬癸 → 巳卯
}
# 양인 (양간만)
YANGIN = {0: 3, 2: 6, 4: 6, 6: 9, 8: 0}

# 삼합 그룹(연지·일지 기준) → (도화, 역마, 화개)
def _samhap_group(branch: int) -> int:
    return branch % 4  # 申子辰=0, 巳酉丑=1, 寅午戌=2, 亥卯未=3


DOHWA = {0: 9, 1: 6, 2: 3, 3: 0}     # 申子辰→酉, 巳酉丑→午, 寅午戌→卯, 亥卯未→子
YEOKMA = {0: 2, 1: 11, 2: 8, 3: 5}   # →寅, →亥, →申, →巳
HWAGAE = {0: 4, 1: 1, 2: 10, 3: 7}   # →辰, →丑, →戌, →未

# 12절(節) → 월지
JIE_TO_BRANCH = {
    "立春": 2, "惊蛰": 3, "清明": 4, "立夏": 5, "芒种": 6, "小暑": 7,
    "立秋": 8, "白露": 9, "寒露": 10, "立冬": 11, "大雪": 0, "小寒": 1,
    "LI_CHUN": 2, "JING_ZHE": 3, "QING_MING": 4, "LI_XIA": 5, "MANG_ZHONG": 6, "XIAO_SHU": 7,
    "LI_QIU": 8, "BAI_LU": 9, "HAN_LU": 10, "LI_DONG": 11, "DA_XUE": 0, "XIAO_HAN": 1,
}
JIE_KO = {2: "입춘", 3: "경칩", 4: "청명", 5: "입하", 6: "망종", 7: "소서",
          8: "입추", 9: "백로", 10: "한로", 11: "입동", 0: "대설", 1: "소한"}

JASI_NEXT_DAY = "next_day"   # 23시부터 다음날 일주
JASI_YAJASI = "yajasi"       # 야자시: 23시대는 당일 일주, 시주는 다음날 기준


# ---------------------------------------------------------------- 작은 도우미
def ganzhi_index(stem: int, branch: int) -> int:
    return (6 * stem - 5 * branch) % 60


def stem_element(stem: int) -> int:
    return stem // 2


def ten_god(day_stem: int, other_stem: int) -> str:
    rel = (stem_element(other_stem) - stem_element(day_stem)) % 5
    same_polarity = (day_stem % 2) == (other_stem % 2)
    return TEN_GODS[rel][0 if same_polarity else 1]


def twelve_stage(stem: int, branch: int) -> str:
    start = CHANGSAENG[stem]
    step = (branch - start) % 12 if stem % 2 == 0 else (start - branch) % 12
    return TWELVE_STAGES[step]


def gongmang(day_stem: int, day_branch: int) -> tuple[int, int]:
    head = (day_branch - day_stem) % 12
    return ((head + 10) % 12, (head + 11) % 12)


def day_ganzhi(date: dt.date) -> int:
    jdn = date.toordinal() + 1721425
    return (jdn + 49) % 60


def year_ganzhi(saju_year: int) -> int:
    return (saju_year - 4) % 60


def month_stem(year_stem: int, month_branch: int) -> int:
    inwol = (year_stem % 5) * 2 + 2
    return (inwol + (month_branch - 2) % 12) % 10


def hour_stem(day_stem: int, hour_branch: int) -> int:
    return ((day_stem % 5) * 2 + hour_branch) % 10


def hour_branch_of(t: dt.datetime) -> int:
    return ((t.hour + 1) // 2) % 12


# ---------------------------------------------------------------- 절기
@dataclass(frozen=True)
class Jie:
    utc: dt.datetime
    branch: int

    @property
    def name(self) -> str:
        return JIE_KO[self.branch]


@lru_cache(maxsize=512)
def _jie_of_table_year(year: int) -> tuple[Jie, ...]:
    table = Lunar.fromYmd(year, 1, 1).getJieQiTable()
    out = []
    for name, solar in table.items():
        if name not in JIE_TO_BRANCH:
            continue
        local = dt.datetime(
            solar.getYear(), solar.getMonth(), solar.getDay(),
            solar.getHour(), solar.getMinute(), solar.getSecond(), tzinfo=BEIJING,
        )
        out.append(Jie(local.astimezone(UTC), JIE_TO_BRANCH[name]))
    return tuple(out)


def jie_around(instant_utc: dt.datetime) -> tuple[Jie, Jie]:
    """주어진 순간 직전의 절입과 직후의 절입."""
    y = instant_utc.year
    events = {j.utc: j for yy in (y - 1, y, y + 1) for j in _jie_of_table_year(yy)}
    ordered = sorted(events.values(), key=lambda j: j.utc)
    prev = max((j for j in ordered if j.utc <= instant_utc), key=lambda j: j.utc)
    nxt = min((j for j in ordered if j.utc > instant_utc), key=lambda j: j.utc)
    return prev, nxt


def jie_list_for_year(year: int) -> list[Jie]:
    """해당 사주 연도(입춘~다음 입춘 전)의 12절."""
    events = {j.utc: j for yy in (year, year + 1) for j in _jie_of_table_year(yy)}
    ordered = sorted(events.values(), key=lambda j: j.utc)
    start = next(j for j in ordered if j.branch == 2 and j.utc.astimezone(SEOUL).year == year)
    i = ordered.index(start)
    return ordered[i:i + 12]


# ---------------------------------------------------------------- 입력과 결과
@dataclass
class BirthInput:
    clock: dt.datetime                 # 시계로 본 출생 시각 (tz 없음). 시각을 모르면 12:00
    gender: str                        # "M" 또는 "F"
    hour_known: bool = True
    tz: dt.tzinfo = SEOUL
    longitude: float | None = 126.98   # None이면 경도 보정 없음
    jasi_mode: str = JASI_NEXT_DAY
    year_gwiin: bool = False           # 연간 기준 천을귀인도 표시


@dataclass
class Pillar:
    key: str            # hour/day/month/year
    label: str          # 시주/일주/월주/연주
    stem: int
    branch: int
    stem_god: str = ""
    branch_god: str = ""
    hidden: list[int] = field(default_factory=list)
    stage: str = ""
    sinsal: list[str] = field(default_factory=list)
    gwiin: bool = False

    @property
    def index(self) -> int:
        return ganzhi_index(self.stem, self.branch)


@dataclass
class LuckPillar:
    stem: int
    branch: int
    age: int | None = None
    year: int | None = None
    month: int | None = None
    stem_god: str = ""
    branch_god: str = ""
    gwiin: bool = False
    current: bool = False


@dataclass
class Result:
    birth: BirthInput
    utc: dt.datetime
    local_used: dt.datetime            # 일주·시주에 쓴 시각
    standard_clock: dt.datetime        # 서머타임을 뺀 표준시
    dst_applied: bool
    correction_minutes: int            # 표준시 대비 보정 분(음수면 늦춤)
    pillars: list[Pillar]              # 시, 일, 월, 연 순서 (시를 모르면 일, 월, 연)
    day_stem: int
    year_stem: int
    year_branch: int
    elements: dict[str, int]
    gwiin_branches: tuple[int, ...]
    gwiin_year_branches: tuple[int, ...]
    gongmang: tuple[int, int]
    daeun_forward: bool
    daeun_number: int
    daeun: list[LuckPillar]
    seun: list[LuckPillar]
    wolun: list[LuckPillar]
    prev_jie: Jie
    next_jie: Jie


# ---------------------------------------------------------------- 본 계산
def _local_times(b: BirthInput) -> tuple[dt.datetime, dt.datetime, dt.datetime, bool]:
    aware = b.clock.replace(tzinfo=b.tz)
    utc = aware.astimezone(UTC)
    dst = aware.dst() or dt.timedelta(0)
    standard = b.clock - dst
    if b.longitude is None:
        local = standard
    else:
        local = (utc + dt.timedelta(hours=b.longitude / 15)).replace(tzinfo=None)
    return utc, local, standard, bool(dst)


def calculate(b: BirthInput, today: dt.date | None = None) -> Result:
    if not (MIN_YEAR <= b.clock.year <= MAX_YEAR):
        raise ValueError(f"{MIN_YEAR}~{MAX_YEAR}년만 계산할 수 있습니다.")
    today = today or dt.datetime.now(SEOUL).date()

    utc, local, standard, dst_applied = _local_times(b)

    # 연주·월주 (절입 기준)
    prev_jie, next_jie = jie_around(utc)
    saju_year = prev_jie.utc.astimezone(SEOUL).year
    if prev_jie.branch == 1:  # 소한(1월)은 아직 입춘 전이므로 전년도
        saju_year -= 1
    y_idx = year_ganzhi(saju_year)
    y_stem, y_branch = y_idx % 10, y_idx % 12
    m_branch = prev_jie.branch
    m_stem = month_stem(y_stem, m_branch)

    # 일주·시주 (지역 시각 기준)
    day_date = local.date()
    h_branch = hour_branch_of(local)
    late_night = local.hour == 23
    if late_night and b.jasi_mode == JASI_NEXT_DAY:
        day_date += dt.timedelta(days=1)
    d_idx = day_ganzhi(day_date)
    d_stem, d_branch = d_idx % 10, d_idx % 12
    stem_for_hour = d_stem
    if late_night and b.jasi_mode == JASI_YAJASI:
        stem_for_hour = day_ganzhi(day_date + dt.timedelta(days=1)) % 10
    h_stem = hour_stem(stem_for_hour, h_branch)

    raw = []
    if b.hour_known:
        raw.append(("hour", "시주", h_stem, h_branch))
    raw += [("day", "일주", d_stem, d_branch), ("month", "월주", m_stem, m_branch), ("year", "연주", y_stem, y_branch)]

    gwiin = CHEONEUL[d_stem]
    gwiin_year = CHEONEUL[y_stem] if b.year_gwiin else ()
    gm = gongmang(d_stem, d_branch)

    sinsal_targets: dict[int, set[str]] = {}
    for base in {y_branch, d_branch}:
        g = _samhap_group(base)
        sinsal_targets.setdefault(DOHWA[g], set()).add("도화")
        sinsal_targets.setdefault(YEOKMA[g], set()).add("역마")
        sinsal_targets.setdefault(HWAGAE[g], set()).add("화개")

    pillars = []
    elements = {e: 0 for e in ELEMENTS}
    for key, label, s, br in raw:
        p = Pillar(key, label, s, br)
        p.stem_god = "일간" if key == "day" else ten_god(d_stem, s)
        p.hidden = HIDDEN_STEMS[br]
        p.branch_god = ten_god(d_stem, HIDDEN_STEMS[br][-1])
        p.stage = twelve_stage(d_stem, br)
        p.gwiin = br in gwiin or br in gwiin_year
        tags = []
        if p.gwiin:
            tags.append("천을귀인")
        if YANGIN.get(d_stem) == br:
            tags.append("양인")
        for name in ("도화", "역마", "화개"):
            if name in sinsal_targets.get(br, set()):
                tags.append(name)
        if key != "day" and br in gm:
            tags.append("공망")
        p.sinsal = tags
        elements[ELEMENTS[stem_element(s)]] += 1
        elements[ELEMENTS[BRANCH_ELEMENT[br]]] += 1
        pillars.append(p)

    def mark(lp: LuckPillar) -> LuckPillar:
        lp.stem_god = ten_god(d_stem, lp.stem)
        lp.branch_god = ten_god(d_stem, HIDDEN_STEMS[lp.branch][-1])
        lp.gwiin = lp.branch in gwiin or lp.branch in gwiin_year
        return lp

    # 대운
    yang_year = y_stem % 2 == 0
    forward = (yang_year and b.gender == "M") or (not yang_year and b.gender == "F")
    gap = (next_jie.utc - utc) if forward else (utc - prev_jie.utc)
    days = gap.total_seconds() / 86400
    daeun_number = min(10, max(1, round(days / 3)))
    birth_year = b.clock.year
    korean_age = today.year - birth_year + 1
    m_idx = ganzhi_index(m_stem, m_branch)
    daeun = []
    for k in range(1, 11):
        idx = (m_idx + k) % 60 if forward else (m_idx - k) % 60
        age = daeun_number + 10 * (k - 1)
        daeun.append(mark(LuckPillar(idx % 10, idx % 12, age=age, year=birth_year + age - 1)))
    for lp in reversed(daeun):
        if korean_age >= lp.age:
            lp.current = True
            break

    # 세운 (올해 앞 2년 ~ 뒤 7년)
    seun = []
    for yr in range(today.year - 2, today.year + 8):
        idx = year_ganzhi(yr)
        seun.append(mark(LuckPillar(idx % 10, idx % 12, year=yr, age=yr - birth_year + 1, current=yr == today.year)))

    # 월운 (올해 사주 연도 기준 입춘월~축월)
    ref = dt.datetime.combine(today, dt.time(12), SEOUL).astimezone(UTC)
    this_saju_year = today.year if ref >= jie_list_for_year(today.year)[0].utc else today.year - 1
    ty_stem = year_ganzhi(this_saju_year) % 10
    now_prev, _ = jie_around(ref)
    wolun = []
    for j in jie_list_for_year(this_saju_year):
        st = month_stem(ty_stem, j.branch)
        start = j.utc.astimezone(SEOUL)
        wolun.append(mark(LuckPillar(st, j.branch, year=start.year, month=start.month,
                                     current=j.utc == now_prev.utc)))

    aware = b.clock.replace(tzinfo=b.tz)
    std_offset = aware.utcoffset() - (aware.dst() or dt.timedelta(0))
    correction = 0
    if b.longitude is not None:
        correction = round((b.longitude / 15 * 3600 - std_offset.total_seconds()) / 60)

    return Result(
        birth=b, utc=utc, local_used=local, standard_clock=standard, dst_applied=dst_applied,
        correction_minutes=correction, pillars=pillars, day_stem=d_stem, year_stem=y_stem,
        year_branch=y_branch, elements=elements, gwiin_branches=gwiin, gwiin_year_branches=gwiin_year,
        gongmang=gm, daeun_forward=forward, daeun_number=daeun_number, daeun=daeun, seun=seun,
        wolun=wolun, prev_jie=prev_jie, next_jie=next_jie,
    )


def today_iljin(today: dt.date | None = None) -> int:
    today = today or dt.datetime.now(SEOUL).date()
    return day_ganzhi(today)


# ---------------------------------------------------------------- 음력 변환
def lunar_to_solar(year: int, month: int, day: int, leap: bool) -> dt.date | None:
    from korean_lunar_calendar import KoreanLunarCalendar

    c = KoreanLunarCalendar()
    if not c.setLunarDate(year, month, day, leap):
        return None
    solar = dt.date.fromisoformat(c.SolarIsoFormat())
    # 되돌려서 같은 음력 날짜인지 확인 (없는 날짜·없는 윤달 걸러내기)
    back = solar_to_lunar(solar)
    if back is None or back != (year, month, day, leap):
        return None
    return solar


def solar_to_lunar(date: dt.date) -> tuple[int, int, int, bool] | None:
    from korean_lunar_calendar import KoreanLunarCalendar

    c = KoreanLunarCalendar()
    if not c.setSolarDate(date.year, date.month, date.day):
        return None
    iso = c.LunarIsoFormat()
    leap = "Intercalation" in iso
    y, m, d = (int(x) for x in iso.split()[0].split("-"))
    return y, m, d, leap
