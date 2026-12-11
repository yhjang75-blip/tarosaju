"""새 문의가 들어오면 운영자에게 이메일로 알린다.

Render 무료 서버는 일반 메일 발송(SMTP 포트)을 막아 두었으므로,
HTTPS로 메일을 보내는 Resend(https://resend.com) API를 쓴다.

필요한 환경변수 (Render > Environment):
  RESEND_API_KEY         Resend에서 만든 API 키 (re_로 시작)
  INQUIRY_NOTIFY_EMAIL   알림 받을 메일 주소. 쉼표로 여러 개 가능
  RESEND_FROM            (선택) 보내는 사람. 기본은 Resend 시험용 주소 onboarding@resend.dev
                         → 이 주소로는 Resend에 가입한 본인 메일로만 보낼 수 있다.

둘 중 하나라도 없으면 알림은 조용히 꺼진다. 알림이 실패해도 문의 접수는 그대로 된다.
"""

import json
import logging
import threading
import urllib.request

from django.conf import settings
from django.urls import reverse

logger = logging.getLogger(__name__)

RESEND_URL = "https://api.resend.com/emails"


def is_enabled():
    return bool(settings.RESEND_API_KEY and settings.INQUIRY_NOTIFY_EMAILS)


def build_message(inquiry, site_name, admin_url):
    target = inquiry.service or inquiry.course
    lines = [
        f"{site_name}에 새 문의가 들어왔어요.",
        "",
        f"종류: {inquiry.get_kind_display()}" + (f" · {target}" if target else ""),
        f"이름: {inquiry.name}",
        f"연락처: {inquiry.phone}",
    ]
    if inquiry.email:
        lines.append(f"이메일: {inquiry.email}")
    lines.append(f"원하는 연락 방법: {inquiry.get_contact_method_display()}")
    if inquiry.preferred_time:
        lines.append(f"희망 일정: {inquiry.preferred_time}")
    lines += ["", "문의 내용:", inquiry.message, "", f"관리자 페이지에서 보기: {admin_url}"]
    subject = f"[{site_name}] 새 {inquiry.get_kind_display()} - {inquiry.name}님"
    return subject, "\n".join(lines)


def _send(subject, text):
    payload = {
        "from": settings.RESEND_FROM,
        "to": settings.INQUIRY_NOTIFY_EMAILS,
        "subject": subject,
        "text": text,
    }
    req = urllib.request.Request(
        RESEND_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.RESEND_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "inquiry-notifier/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            res.read()
    except Exception:  # 알림 실패가 문의 접수를 막으면 안 된다
        logger.exception("문의 알림 메일을 보내지 못했습니다")


def notify_new_inquiry(inquiry, request):
    if not is_enabled():
        return
    from core.models import SiteSetting

    site_name = SiteSetting.load().site_name
    admin_url = request.build_absolute_uri(reverse("admin:contact_inquiry_change", args=[inquiry.pk]))
    subject, text = build_message(inquiry, site_name, admin_url)
    if settings.INQUIRY_NOTIFY_ASYNC:
        # 방문자가 메일 발송을 기다리지 않게 뒤에서 보낸다
        threading.Thread(target=_send, args=(subject, text), daemon=True).start()
    else:
        _send(subject, text)
