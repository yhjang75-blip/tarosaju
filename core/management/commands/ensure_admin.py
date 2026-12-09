"""
환경변수로 관리자 계정을 만든다. Render 무료 요금제에는 명령창(Shell)이 없어서
배포할 때(build.sh) 이 명령으로 계정을 준비한다.

    DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_PASSWORD, (선택) DJANGO_SUPERUSER_EMAIL

- 계정이 없으면 만든다.
- 이미 있으면 건드리지 않는다. 비밀번호는 관리자 페이지에서 바꾼다.
- DJANGO_SUPERUSER_RESET_PASSWORD=1 이면 비밀번호를 환경변수 값으로 다시 맞춘다 (비밀번호를 잊었을 때).
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "환경변수로 관리자 계정을 준비합니다."

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        if not username or not password:
            self.stdout.write("관리자 계정 환경변수가 없어 건너뜀")
            return
        if len(password) < 10:
            self.stderr.write("DJANGO_SUPERUSER_PASSWORD는 10자 이상이어야 합니다. 계정을 만들지 않았습니다.")
            return

        User = get_user_model()
        user = User.objects.filter(username=username).first()
        if user is None:
            User.objects.create_superuser(username, os.environ.get("DJANGO_SUPERUSER_EMAIL", ""), password)
            self.stdout.write(self.style.SUCCESS(f"관리자 계정 '{username}'을 만들었습니다."))
        elif os.environ.get("DJANGO_SUPERUSER_RESET_PASSWORD") == "1":
            user.set_password(password)
            user.is_staff = user.is_superuser = user.is_active = True
            user.save()
            self.stdout.write(self.style.SUCCESS(f"관리자 계정 '{username}'의 비밀번호를 다시 설정했습니다."))
        else:
            self.stdout.write(f"관리자 계정 '{username}'이 이미 있습니다.")
