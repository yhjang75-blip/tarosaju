from django import forms

from academy.models import Course
from consulting.models import Service

from .models import Review


class ReviewForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)  # 스팸 방지
    agreed_to_publish = forms.BooleanField(
        label="후기를 사이트에 공개하는 데 동의합니다. 이름은 '김**'처럼 가려집니다. (필수)",
        required=True,
        error_messages={"required": "공개 동의를 해 주셔야 후기를 남길 수 있어요."},
    )

    class Meta:
        model = Review
        fields = ["kind", "service", "course", "name", "rating", "text", "agreed_to_publish"]
        widgets = {
            "kind": forms.RadioSelect,
            "rating": forms.RadioSelect,
            "name": forms.TextInput(attrs={"placeholder": "홍길동"}),
            "text": forms.Textarea(attrs={"rows": 5, "placeholder": "상담이나 수업에서 좋았던 점, 아쉬웠던 점을 자유롭게 적어 주세요."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].queryset = Service.objects.published()
        self.fields["service"].empty_label = "선택 안 함"
        self.fields["course"].queryset = Course.objects.published()
        self.fields["course"].empty_label = "선택 안 함"

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) < 10:
            raise forms.ValidationError("10자 이상 적어 주세요.")
        return text

    def is_spam(self):
        return bool(self.cleaned_data.get("website"))
