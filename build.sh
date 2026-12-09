#!/usr/bin/env bash
# Render가 배포할 때마다 실행하는 준비 스크립트
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py load_sample_data --if-empty   # 처음 한 번만 예시 데이터를 넣는다
python manage.py ensure_admin                   # 관리자 계정 준비
