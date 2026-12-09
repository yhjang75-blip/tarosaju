"""상호를 '별빛 상담소'에서 '비취연'으로 바꾼다.

운영자가 관리자 페이지에서 이미 다른 값으로 고친 칸은 건드리지 않고,
처음 기본값 그대로인 칸만 새 기본값으로 바꾼다.
"""

from django.db import migrations

CHANGES = {
    "SiteSetting": {
        "site_name": ("별빛 상담소", "비취연"),
        "tagline": ("사주와 타로로 마음의 길을 함께 찾습니다", "사주·타로·수비학으로 마음의 길을 함께 찾습니다"),
        "hero_text": (
            "답답한 마음, 앞이 보이지 않는 선택의 순간.\n"
            "사주명리와 타로, 그리고 심리상담으로 지금 내 자리를 차분히 살펴봅니다.",
            "답답한 마음, 앞이 보이지 않는 선택의 순간.\n"
            "사주명리와 타로, 수비학, 그리고 심리상담으로 지금 내 자리를 차분히 살펴봅니다.",
        ),
    },
    "Profile": {
        "name": ("별빛 선생님", "비취연 선생님"),
        "title": ("사주명리 상담가 · 타로 리더 · 심리상담사", "사주명리 상담가 · 타로 리더 · 수비학 · 심리상담사"),
    },
}


def forward(apps, schema_editor):
    for model_name, fields in CHANGES.items():
        Model = apps.get_model("core", model_name)
        for field, (old, new) in fields.items():
            Model.objects.filter(**{field: old}).update(**{field: new})


def backward(apps, schema_editor):
    for model_name, fields in CHANGES.items():
        Model = apps.get_model("core", model_name)
        for field, (old, new) in fields.items():
            Model.objects.filter(**{field: new}).update(**{field: old})


class Migration(migrations.Migration):
    dependencies = [("core", "0004_alter_profile_name_alter_profile_title_and_more")]
    operations = [migrations.RunPython(forward, backward)]
