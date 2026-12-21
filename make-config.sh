#!/usr/bin/env bash
# .env のパスワードをテンプレートに埋めて config/pjsip.conf を生成する。
# 生成物は .gitignore 済みなので、パスワードがGitHubに上がらない。
set -euo pipefail
cd "$(dirname "$0")"
[ -f .env ] || { echo ".env がない。.env.example をコピーしてパスワードを変えて"; exit 1; }
set -a; . ./.env; set +a
sed -e "s/__EXT1001_PASS__/${EXT1001_PASS}/" \
    -e "s/__EXT1002_PASS__/${EXT1002_PASS}/" \
    config/pjsip.conf.template > config/pjsip.conf
echo "config/pjsip.conf を生成した"
