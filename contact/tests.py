import json
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from contact.models import Inquiry

VALID = {
    "kind": "visit",
    "name": "홍길동",
    "phone": "010-1234-5678",
    "contact_method": "phone",
    "preferred_time": "다음 달 축제 기간",
    "message": "회사 행사에 타로 부스를 열고 싶어요.",
    "privacy_agreed": "on",
}


@override_settings(INQUIRY_NOTIFY_ASYNC=False)
class InquiryNotifyTests(TestCase):
    @override_settings(RESEND_API_KEY="re_test", INQUIRY_NOTIFY_EMAILS=["owner@example.com"])
    def test_sends_email_on_new_inquiry(self):
        with mock.patch("contact.notify.urllib.request.urlopen") as urlopen:
            res = self.client.post(reverse("contact:inquiry"), VALID)
        self.assertRedirects(res, reverse("contact:done"))
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.resend.com/emails")
        self.assertEqual(req.headers["Authorization"], "Bearer re_test")
        body = json.loads(req.data)
        self.assertEqual(body["to"], ["owner@example.com"])
        self.assertIn("홍길동", body["subject"])
        self.assertIn("출장·행사 상담 문의", body["text"])
        self.assertIn("010-1234-5678", body["text"])
        self.assertIn("회사 행사에 타로 부스", body["text"])
        inquiry = Inquiry.objects.get()
        self.assertIn(f"/admin/contact/inquiry/{inquiry.pk}/change/", body["text"])

    @override_settings(RESEND_API_KEY="", INQUIRY_NOTIFY_EMAILS=["owner@example.com"])
    def test_no_email_without_key(self):
        with mock.patch("contact.notify.urllib.request.urlopen") as urlopen:
            self.client.post(reverse("contact:inquiry"), VALID)
        urlopen.assert_not_called()
        self.assertEqual(Inquiry.objects.count(), 1)

    @override_settings(RESEND_API_KEY="re_test", INQUIRY_NOTIFY_EMAILS=["owner@example.com"])
    def test_inquiry_saved_even_if_email_fails(self):
        with mock.patch("contact.notify.urllib.request.urlopen", side_effect=OSError("down")), \
                self.assertLogs("contact.notify", level="ERROR"):
            res = self.client.post(reverse("contact:inquiry"), VALID)
        self.assertRedirects(res, reverse("contact:done"))
        self.assertEqual(Inquiry.objects.count(), 1)

    @override_settings(RESEND_API_KEY="re_test", INQUIRY_NOTIFY_EMAILS=["owner@example.com"])
    def test_spam_is_not_notified(self):
        with mock.patch("contact.notify.urllib.request.urlopen") as urlopen:
            self.client.post(reverse("contact:inquiry"), {**VALID, "website": "http://spam"})
        urlopen.assert_not_called()
