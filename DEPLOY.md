# 무료 배포 안내서 (Render + Neon + Cloudflare)

이 안내서를 순서대로 따라 하면 사이트가 인터넷에 올라갑니다. 예상 시간은 1~2시간입니다.
가입은 모두 **사이트 운영자(친구분) 명의**로 하는 것을 권합니다. 나중에 소유권을 옮기기가 번거롭습니다.

## 전체 구성

```
방문자 ──▶ Cloudflare (도메인·보안, 무료) ──▶ Render (사이트 실행, 무료)
                                                  ├─▶ Neon (데이터베이스, 무료)
                                                  └─▶ Cloudflare R2 (사진 저장, 무료 10GB)
```

| 서비스 | 하는 일 | 꼭 필요한가 |
|--------|---------|-------------|
| GitHub | 사이트 코드를 보관하고, Render가 여기서 코드를 가져감 | 필수 |
| Render | 사이트를 실행 | 필수 |
| Neon | 문의·후기·가격표 등 데이터를 저장 | 필수 |
| UptimeRobot | 무료 서버가 잠들지 않게 5분마다 방문 | 권장 |
| Cloudflare R2 | 관리자 페이지에서 올리는 사진(상담가 사진, 칼럼 이미지) 저장 | 사진을 올릴 때만 |
| Cloudflare 도메인 | `bichwiyeon.kr` 같은 내 주소 | 선택 (연 1~2만 원) |

> **무료 요금제의 한계**
> - Render 무료 서버는 15분 동안 방문이 없으면 잠들고, 다음 방문 때 깨어나느라 30초~1분 걸립니다. 4단계의 UptimeRobot으로 대부분 막을 수 있습니다.
> - Render 무료 서버는 한 달에 750시간까지 쓸 수 있습니다. 사이트 하나를 한 달 내내 켜 두어도(약 744시간) 들어갑니다.
> - Neon 무료 데이터베이스는 1GB까지 저장됩니다. 문의·후기·꿈풀이 같은 글만 저장하므로 넘을 일이 거의 없습니다. 사진은 Neon이 아니라 R2에 저장합니다.
> - 무료 서비스는 조건이 바뀔 수 있습니다(위 내용은 2026년 12월 기준). 손님이 늘면 Render 유료(월 $7 정도)로 버튼 하나로 올릴 수 있고, 코드는 바꿀 필요가 없습니다.

> **왜 사이트 전체를 Cloudflare에 올리지 않나요?**
> Cloudflare에서 Python 사이트를 돌리는 Workers는 무료 요금제에서 요청 하나당 계산 시간을 **10ms(0.01초)** 까지만 허용합니다.
> 이 사이트의 만세력·운세 계산은 개발 PC에서도 한 번에 3~7ms가 걸리고, Workers 안에서는 이보다 몇 배 느려집니다. 그래서 무료 요금제에서는 계산 페이지에 오류가 날 가능성이 큽니다.
> 유료 요금제(월 $5)에서는 돌릴 수 있지만, 데이터베이스를 Cloudflare D1으로 바꾸는 큰 공사가 필요하고 아직 Django 지원이 새 기능이라 제약이 있습니다.
> 그래서 **사이트 실행은 Render, 도메인·보안·사진 저장은 Cloudflare**로 나누어 0원으로 운영합니다.

## 배포 전 점검 (개발을 도와주는 분이 할 일)

- [ ] 테스트 통과: `python manage.py test`
- [ ] 운영 설정 점검: `DJANGO_DEBUG=0 DJANGO_SECRET_KEY=아무거나50자이상 python manage.py check --deploy`
- [ ] 정적 파일 모으기 확인: 같은 환경변수로 `python manage.py collectstatic --no-input`
- [ ] 모든 변경을 커밋한 뒤 GitHub에 올리기(1단계)

---

## 1단계. GitHub에 코드 올리기

1. https://github.com 에 가입합니다.
2. 오른쪽 위 **+ → New repository**를 누릅니다.
   - Repository name: `bichwiyeon-site` (원하는 이름)
   - **Private**(비공개)를 고릅니다.
   - Create repository를 누릅니다.
3. 이 폴더의 코드를 올립니다. (개발을 도와준 분께 "GitHub에 올려 달라"고 하면 됩니다.)
   - `db.sqlite3`, `.venv`, `media` 폴더는 올라가지 않도록 이미 설정되어 있습니다.

## 2단계. Neon 데이터베이스 만들기

1. https://neon.com 에 가입합니다 (GitHub 계정으로 가입하면 편합니다).
2. **Create project**
   - Project name: `bichwiyeon`
   - Region: **AWS Asia Pacific (Singapore)** ← Render와 같은 지역이어야 빠릅니다.
3. 만들어지면 **Connection string**이 보입니다. `postgresql://...` 로 시작하는 주소 전체를 복사해 메모장에 둡니다.
   - 이 주소에는 비밀번호가 들어 있습니다. 다른 사람에게 보여 주지 마세요.

## 3단계. Render에 사이트 올리기

1. https://render.com 에 **GitHub 계정으로** 가입합니다.
2. 대시보드에서 **New + → Blueprint**를 누릅니다.
3. 1단계에서 만든 저장소(`bichwiyeon-site`)를 고릅니다. Render가 `render.yaml` 파일을 읽어 설정을 자동으로 채웁니다.
4. 입력하라고 나오는 값을 채웁니다.

   | 이름 | 넣을 값 |
   |------|---------|
   | `DATABASE_URL` | 2단계에서 복사한 Neon 주소 |
   | `DJANGO_SUPERUSER_USERNAME` | 관리자 아이디 (예: `owner`) |
   | `DJANGO_SUPERUSER_PASSWORD` | 관리자 비밀번호 (**10자 이상**, 다른 곳에서 안 쓰는 것) |
   | `DJANGO_ALLOWED_HOSTS` | 지금은 비워 둡니다 (6단계에서 도메인을 넣음) |
   | `R2_...` 5개 | 지금은 비워 둡니다 (5단계) |

5. **Apply**를 누르면 배포가 시작됩니다. 5~10분 걸립니다.
6. 끝나면 `https://bichwiyeon.onrender.com` 같은 주소가 생깁니다. 열어서 별이 떨어지는 메인 화면이 나오는지 확인합니다.
7. `주소/admin` 으로 들어가 4번에서 정한 아이디·비밀번호로 로그인합니다.
   - 예시 가격표, 교육 과정, 꿈풀이 등은 첫 배포 때 자동으로 들어갑니다.
   - 이후 배포에서는 다시 넣지 않으니, 관리자 페이지에서 지운 예시가 되살아나지 않습니다.

> **이름이 이미 쓰이고 있다면**: `bichwiyeon`이라는 이름이 이미 있으면 Render가 다른 주소를 줍니다. 실제 주소는 Render 대시보드 위쪽에서 확인하세요.

> **관리자 비밀번호를 잊었다면**: Render → 사이트 → Environment에서 `DJANGO_SUPERUSER_PASSWORD`를 새 비밀번호로 바꾸고, `DJANGO_SUPERUSER_RESET_PASSWORD`를 `1`로 추가한 뒤 **Manual Deploy**를 누릅니다. 로그인이 되면 `DJANGO_SUPERUSER_RESET_PASSWORD`는 지워 주세요.

## 4단계. 서버가 잠들지 않게 하기 (UptimeRobot)

1. https://uptimerobot.com 에 가입합니다 (무료).
2. **+ New monitor**
   - Monitor type: **HTTP(s)**
   - URL: `https://내주소.onrender.com/healthz`
   - Monitoring interval: **5 minutes**
3. 저장합니다. 이제 5분마다 방문해서 서버가 깨어 있고, 사이트가 멈추면 이메일로 알려 줍니다.
   - `/healthz`는 데이터베이스를 건드리지 않는 가벼운 주소라서, Neon 무료 사용량을 쓰지 않습니다.

## 5단계. 사진 저장소 연결하기 (Cloudflare R2, 선택)

Render 무료 서버는 다시 시작할 때마다 서버에 저장된 파일이 지워집니다. **관리자 페이지에서 사진(상담가 사진, 칼럼 이미지)을 올리려면 이 단계가 꼭 필요합니다.** 사진을 쓰지 않는다면 건너뛰어도 됩니다.

1. https://dash.cloudflare.com 에 가입합니다.
2. 왼쪽 메뉴 **R2 Object Storage**를 엽니다. 처음에는 결제 수단 등록을 요구합니다. 월 10GB까지는 무료이고, 사진 몇백 장이면 넘을 일이 없습니다.
3. **Create bucket** → 이름 `bichwiyeon-media` → 만들기
4. 만든 버킷 → **Settings → Public access → R2.dev subdomain → Allow**
   - `pub-xxxxxxxx.r2.dev` 주소가 생깁니다. 이것이 `R2_PUBLIC_DOMAIN`입니다 (`https://` 없이).
5. R2 첫 화면 오른쪽 **API → Manage API tokens → Create API token**
   - Permissions: **Object Read & Write**
   - Specify bucket: `bichwiyeon-media`
   - 만들면 **Access Key ID**와 **Secret Access Key**가 나옵니다. 이 화면을 닫으면 다시 볼 수 없으니 바로 복사하세요.
6. R2 첫 화면에 보이는 **Account ID**도 복사합니다.
7. Render → 사이트 → **Environment**에 넣고 저장합니다. 저장하면 자동으로 다시 배포됩니다.

   | 이름 | 값 |
   |------|----|
   | `R2_ACCOUNT_ID` | Account ID |
   | `R2_ACCESS_KEY_ID` | Access Key ID |
   | `R2_SECRET_ACCESS_KEY` | Secret Access Key |
   | `R2_BUCKET` | `bichwiyeon-media` |
   | `R2_PUBLIC_DOMAIN` | `pub-xxxxxxxx.r2.dev` |

8. 관리자 페이지 → 상담가 소개에서 사진을 올리고, 사이트에 사진이 보이면 성공입니다.

## 6단계. 내 도메인 연결하기 (선택)

1. **도메인 사기**
   - `.com`: Cloudflare 대시보드 → **Domain Registration**에서 원가(연 $10 정도)에 살 수 있습니다.
   - `.kr`, `.co.kr`: 가비아 등 국내 업체에서 산 뒤, 그 업체 관리 화면에서 **네임서버를 Cloudflare가 알려 주는 두 개로 바꿉니다** (Cloudflare → Add a site → Free 플랜 선택 시 안내됨).
2. **Render에 도메인 등록**: Render → 사이트 → **Settings → Custom Domains → Add**
   - `bichwiyeon.kr`와 `www.bichwiyeon.kr` 두 개를 추가합니다.
3. **Cloudflare DNS 설정**: Cloudflare → 도메인 → **DNS → Records**

   | Type | Name | Target | Proxy |
   |------|------|--------|-------|
   | CNAME | `@` | `bichwiyeon.onrender.com` | 켬 (주황 구름) |
   | CNAME | `www` | `bichwiyeon.onrender.com` | 켬 (주황 구름) |

4. Cloudflare → **SSL/TLS → Overview → Full (strict)** 로 바꿉니다. 이걸 안 하면 "리디렉션이 너무 많습니다" 오류가 납니다.
5. Render → Environment → `DJANGO_ALLOWED_HOSTS` 에 `bichwiyeon.kr,www.bichwiyeon.kr` 를 넣고 저장합니다.
6. Render의 Custom Domains 화면에서 두 도메인이 **Verified**가 되면 끝입니다. 몇 분에서 몇 시간 걸릴 수 있습니다.
7. UptimeRobot 주소도 새 도메인으로 바꿔 둡니다.

## 7단계. 검색에 나오게 하기

도메인을 연결한 뒤에 합니다 (README.md의 "검색 노출" 참고).
1. 네이버 서치어드바이저(https://searchadvisor.naver.com), 구글 서치콘솔(https://search.google.com/search-console)에 사이트를 등록합니다.
2. 확인용 HTML 태그의 `content="..."` 값을 관리자 페이지 → 사이트 설정 → 검색 노출에 붙여 넣습니다.
3. 두 곳 모두에 `https://내도메인/sitemap.xml` 을 제출합니다.

---

## 8단계. 새 문의를 이메일로 받기 (Resend, 무료)

Render 무료 서버는 일반 메일 발송(SMTP)을 막아 두어서, 웹 방식으로 메일을 보내는 **Resend**를 씁니다.
무료로 하루 100통, 한 달 3,000통까지 보낼 수 있습니다.

1. https://resend.com 에서 **알림을 받을 메일 주소로** 가입합니다.
   (도메인 없이 쓰는 동안에는 가입한 본인 메일로만 알림을 보낼 수 있습니다.)
2. 왼쪽 **API Keys → Create API Key**를 누릅니다. 이름은 `bichwiyeon`, 권한은 **Sending access**로 하고, 나온 키(`re_`로 시작)를 복사합니다. 키는 한 번만 보이니 바로 쓰세요.
3. Render → bichwiyeon → **Environment**에 두 값을 넣고 저장합니다.
   - `RESEND_API_KEY` = 복사한 키
   - `INQUIRY_NOTIFY_EMAIL` = 1번에서 가입한 메일 주소
4. 저장하면 다시 배포됩니다. 끝나면 사이트의 문의하기에서 시험 문의를 하나 남겨 메일이 오는지 확인합니다.
   처음 몇 통은 **스팸함**에 들어갈 수 있으니, 스팸함에 있으면 "스팸 아님"으로 표시해 주세요.

메일에는 문의 종류, 이름, 연락처, 희망 일정, 문의 내용과 관리자 페이지 바로가기 링크가 들어갑니다.
메일이 안 와도 문의는 관리자 페이지 **문의 접수함**에 그대로 쌓입니다.
나중에 내 도메인을 Resend에 연결하면 `RESEND_FROM`(예: `비취연 <noreply@내도메인>`)을 넣고 여러 주소로 보낼 수 있습니다.

## 운영하면서

- **코드를 고치면**: GitHub에 올리기만 하면 Render가 자동으로 다시 배포합니다.
- **데이터 백업**: Neon 대시보드 → **Branches / Restore**에서 최근 시점으로 되돌릴 수 있습니다. 무료 요금제는 되돌릴 수 있는 기간이 짧으니, 중요한 시기에는 관리자 페이지에서 문의 목록을 따로 정리해 두세요.
- **오류가 나면**: Render → 사이트 → **Logs**에서 빨간 줄을 확인합니다. 개발을 도와준 분께 이 내용을 보내 주시면 됩니다.
- **비밀 값 관리**: Neon 주소, 관리자 비밀번호, R2 키는 Render의 Environment에만 넣습니다. 코드나 GitHub에는 절대 넣지 않습니다.
