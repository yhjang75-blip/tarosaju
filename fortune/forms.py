import datetime as dt

from django import forms

from manse import engine as E


class FortuneForm(forms.Form):
    calendar = forms.ChoiceField(
        label="달력", choices=[("solar", "양력"), ("lunar", "음력"), ("lunar_leap", "음력 윤달")],
        widget=forms.RadioSelect, initial="solar",
    )
    year = forms.IntegerField(label="년", min_value=1900, max_value=2050,
                              widget=forms.NumberInput(attrs={"placeholder": "1990", "inputmode": "numeric"}))
    month = forms.TypedChoiceField(label="월", coerce=int, choices=[(m, f"{m}월") for m in range(1, 13)])
    day = forms.TypedChoiceField(label="일", coerce=int, choices=[(d, f"{d}일") for d in range(1, 32)])

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        y, m, d = data["year"], data["month"], data["day"]
        if data["calendar"] == "solar":
            try:
                data["birth"] = dt.date(y, m, d)
            except ValueError:
                raise forms.ValidationError("없는 날짜예요. 년·월·일을 다시 확인해 주세요.")
        else:
            solar = E.lunar_to_solar(y, m, d, data["calendar"] == "lunar_leap")
            if solar is None:
                raise forms.ValidationError("음력으로 없는 날짜예요. 윤달 여부와 날짜를 확인해 주세요.")
            data["birth"] = solar
        return data
