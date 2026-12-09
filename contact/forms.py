import re

from django import forms

from academy.models import Course
from consulting.models import Service

from .models import Inquiry

PHONE_RE = re.compile(r"^[0-9\-\s+()]{8,20}$")


class InquiryForm(forms.ModelForm):
    # 스팸 방지용 숨은 칸. 사람은 채우지 않는다.
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    privacy_agreed = forms.BooleanField(
        label="개인정보 수집·이용에 동의합니다. (필수)",
        required=True,
        error_messages={"required": "개인정보 수집·이용에 동의해 주셔야 문의를 보낼 수 있어요."},
    )

    class Meta:
        model = Inquiry
        fields = [
            "kind",
            "service",
            "course",
            "name",
            "phone",
            "email",
            "contact_method",
            "preferred_time",
            "message",
            "privacy_agreed",
        ]
        widgets = {
            "kind": forms.RadioSelect,
            "contact_method": forms.RadioSelect,
            "name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "홍길동"}),
            "phone": forms.TextInput(
                attrs={"autocomplete": "tel", "inputmode": "tel", "placeholder": "010-1234-5678"}
            ),
            "email": forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "선택 입력"}),
            "preferred_time": forms.TextInput(attrs={"placeholder": "예: 다음 주 평일 저녁"}),
            "message": forms.Textarea(
                attrs={"rows": 5, "placeholder": "궁금한 점이나 고민을 편하게 적어 주세요."}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.published()
        self.fields["service"].empty_label = "선택 안 함"
        self.fields["service"].required = False
        self.fields["course"].queryset = Course.objects.published()
        self.fields["course"].empty_label = "선택 안 함"
        self.fields["course"].required = False

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not PHONE_RE.match(phone):
            raise forms.ValidationError("연락처를 다시 확인해 주세요. 예: 010-1234-5678")
        return phone

    def is_spam(self):
        return bool(self.cleaned_data.get("website"))
