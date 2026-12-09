import datetime as dt

from django import forms

from . import engine

# 출생지 경도 (지방평균시 보정용)
CITIES = [
    ("seoul", "서울", 126.98),
    ("incheon", "인천", 126.71),
    ("suwon", "수원·경기 남부", 127.03),
    ("chuncheon", "춘천", 127.73),
    ("gangneung", "강릉", 128.90),
    ("cheongju", "청주", 127.49),
    ("daejeon", "대전", 127.38),
    ("jeonju", "전주", 127.15),
    ("gwangju", "광주", 126.85),
    ("mokpo", "목포", 126.39),
    ("daegu", "대구", 128.60),
    ("andong", "안동", 128.73),
    ("pohang", "포항", 129.37),
    ("ulsan", "울산", 129.31),
    ("busan", "부산", 129.08),
    ("changwon", "창원", 128.68),
    ("jeju", "제주", 126.53),
]
CITY_LONGITUDE = {key: lon for key, _, lon in CITIES}

CALENDAR_CHOICES = [("solar", "양력"), ("lunar", "음력"), ("lunar_leap", "음력 윤달")]
HOUR_CHOICES = [("", "모름")] + [(str(h), f"{h}시") for h in range(24)]
MINUTE_CHOICES = [(str(m), f"{m}분") for m in range(60)]


class ManseForm(forms.Form):
    name = forms.CharField(label="이름", max_length=20, required=False,
                           widget=forms.TextInput(attrs={"placeholder": "선택 입력"}))
    gender = forms.ChoiceField(label="성별", choices=[("F", "여성"), ("M", "남성")],
                               widget=forms.RadioSelect, initial="F")
    calendar = forms.ChoiceField(label="달력", choices=CALENDAR_CHOICES,
                                 widget=forms.RadioSelect, initial="solar")
    year = forms.IntegerField(label="년", min_value=engine.MIN_YEAR, max_value=engine.MAX_YEAR,
                              widget=forms.NumberInput(attrs={"placeholder": "1990", "inputmode": "numeric"}))
    month = forms.TypedChoiceField(label="월", coerce=int, choices=[(m, f"{m}월") for m in range(1, 13)])
    day = forms.TypedChoiceField(label="일", coerce=int, choices=[(d, f"{d}일") for d in range(1, 31 + 1)])
    hour = forms.ChoiceField(label="시", choices=HOUR_CHOICES, required=False)
    minute = forms.ChoiceField(label="분", choices=MINUTE_CHOICES, required=False, initial="0")
    city = forms.ChoiceField(label="태어난 곳", choices=[(k, n) for k, n, _ in CITIES], initial="seoul")
    correction = forms.BooleanField(label="출생지 경도로 시각 보정", required=False)
    jasi_mode = forms.ChoiceField(
        label="자시 처리",
        choices=[
            (engine.JASI_NEXT_DAY, "23시부터 다음날"),
            (engine.JASI_YAJASI, "야자시 적용"),
        ],
        widget=forms.RadioSelect,
    )

    error_messages = {
        "bad_solar": "없는 날짜예요. 년·월·일을 다시 확인해 주세요.",
        "bad_lunar": "음력으로 없는 날짜예요. 윤달 여부와 날짜를 확인해 주세요.",
        "lunar_range": "음력은 1900~2050년까지 계산할 수 있어요.",
    }

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        y, m, d = data["year"], data["month"], data["day"]
        cal = data["calendar"]
        if cal == "solar":
            try:
                solar = dt.date(y, m, d)
            except ValueError:
                raise forms.ValidationError(self.error_messages["bad_solar"])
            lunar = engine.solar_to_lunar(solar) if y <= 2050 else None
        else:
            if y > 2050:
                raise forms.ValidationError(self.error_messages["lunar_range"])
            leap = cal == "lunar_leap"
            solar = engine.lunar_to_solar(y, m, d, leap)
            if solar is None:
                raise forms.ValidationError(self.error_messages["bad_lunar"])
            lunar = (y, m, d, leap)
        if not (engine.MIN_YEAR <= solar.year <= engine.MAX_YEAR):
            raise forms.ValidationError(f"{engine.MIN_YEAR}~{engine.MAX_YEAR}년만 계산할 수 있어요.")

        hour_known = data.get("hour") not in (None, "")
        hour = int(data["hour"]) if hour_known else 12
        minute = int(data.get("minute") or 0) if hour_known else 0
        data["solar_date"] = solar
        data["lunar_date"] = lunar
        data["birth"] = engine.BirthInput(
            clock=dt.datetime.combine(solar, dt.time(hour, minute)),
            gender=data["gender"],
            hour_known=hour_known,
            longitude=CITY_LONGITUDE[data["city"]] if data.get("correction") else None,
            jasi_mode=data["jasi_mode"],
        )
        return data


class ConvertForm(forms.Form):
    direction = forms.ChoiceField(
        label="변환", choices=[("s2l", "양력 → 음력"), ("l2s", "음력 → 양력")],
        widget=forms.RadioSelect, initial="s2l",
    )
    year = forms.IntegerField(label="년", min_value=1900, max_value=2050,
                              widget=forms.NumberInput(attrs={"placeholder": "1990", "inputmode": "numeric"}))
    month = forms.TypedChoiceField(label="월", coerce=int, choices=[(m, f"{m}월") for m in range(1, 13)])
    day = forms.TypedChoiceField(label="일", coerce=int, choices=[(d, f"{d}일") for d in range(1, 32)])
    leap = forms.BooleanField(label="윤달", required=False)

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        y, m, d = data["year"], data["month"], data["day"]
        if data["direction"] == "s2l":
            try:
                solar = dt.date(y, m, d)
            except ValueError:
                raise forms.ValidationError("없는 날짜예요.")
            lunar = engine.solar_to_lunar(solar)
            if lunar is None:
                raise forms.ValidationError("변환할 수 없는 날짜예요.")
        else:
            solar = engine.lunar_to_solar(y, m, d, data.get("leap", False))
            if solar is None:
                raise forms.ValidationError("음력으로 없는 날짜예요. 윤달 여부를 확인해 주세요.")
            lunar = (y, m, d, data.get("leap", False))
        data["solar"], data["lunar"] = solar, lunar
        return data
