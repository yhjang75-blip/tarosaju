"""상담가 활동명을 '마스터 은비'로, 상담 전화번호를 넣고, 상호 이야기 칸과 출장 상담 FAQ를 더한다.

운영자가 관리자 페이지에서 이미 다른 값으로 고친 칸은 건드리지 않는다.
"""

from django.db import migrations, models

OLD_NAMES = ["비취연 선생님", "별빛 선생님"]
NEW_NAME = "마스터 은비"
PHONE = "010-3691-2957"
VISIT_FAQ = (
    "출장 상담도 가능한가요?",
    "네, 출장 상담을 전문으로 합니다. 개인 상담은 원하시는 장소로 찾아가고, 기업·기관 행사나 축제, "
    "워크숍, 모임에는 상담 부스를 열어 여러 분을 만나 뵙습니다. 날짜와 장소, 예상 인원을 알려 주시면 "
    "맞춰 안내해 드려요.",
)


def forward(apps, schema_editor):
    Profile = apps.get_model("core", "Profile")
    SiteSetting = apps.get_model("core", "SiteSetting")
    Faq = apps.get_model("content", "Faq")
    Profile.objects.filter(name__in=OLD_NAMES).update(name=NEW_NAME)
    SiteSetting.objects.filter(phone="").update(phone=PHONE)
    if Faq.objects.exists():  # 빈 DB는 load_sample_data가 채운다
        question, answer = VISIT_FAQ
        Faq.objects.get_or_create(
            question=question,
            defaults=dict(category="consulting", answer=answer, is_published=True, order=4),
        )


def backward(apps, schema_editor):
    Profile = apps.get_model("core", "Profile")
    Profile.objects.filter(name=NEW_NAME).update(name=OLD_NAMES[0])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0005_rename_to_bichwiyeon'),
        ('content', '0002_alter_article_category'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitesetting',
            name='name_hanja',
            field=models.CharField(blank=True, default='翡翠淵', help_text='상호 이야기 위에 작게 표시됩니다. 비워 두면 숨겨집니다.', max_length=20, verbose_name='상호 한자'),
        ),
        migrations.AddField(
            model_name='sitesetting',
            name='name_story',
            field=models.TextField(blank=True, default='보석 비취(翡翠)에서 영감을 받은 이름으로, 비취처럼 맑고 고귀한 연못(淵)을 뜻합니다.\n깊은 연못이 맑은 물을 고요히 품듯, 이곳을 찾아 주신 한 분 한 분과의 만남을 귀하고 아름다운 인연(緣)으로 소중히 여기겠습니다.\n맑은 물이 차오르듯 좋은 기운과 복이 가득 깃들기를 바라는 마음을 담았습니다.', help_text='메인과 상담가 소개 페이지에 나오는 상호 뜻풀이. 비워 두면 숨겨집니다.', verbose_name='상호 이야기'),
        ),
        migrations.AlterField(
            model_name='profile',
            name='name',
            field=models.CharField(default='마스터 은비', max_length=30, verbose_name='이름(활동명)'),
        ),
        migrations.AlterField(
            model_name='sitesetting',
            name='phone',
            field=models.CharField(blank=True, default='010-3691-2957', max_length=30, verbose_name='전화번호'),
        ),
        migrations.RunPython(forward, backward),
    ]
