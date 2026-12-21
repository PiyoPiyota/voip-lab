# VoIP内線ラボ

自宅に小さい電話会社を作る実験。Asteriskで内線1001/1002を登録し、
SIP（かける・切るの合図）とRTP（声そのもの）の2本立てを観察する。

## 構成

- Asterisk 20（実機: Linux Mint）/ Docker Compose構成も同梱（andrius/asterisk:22）
- 内線: 1001 / 1002（PJSIP、ulaw/alaw）
- エコーテスト: 9999
- SIP: UDP 5060 / RTP: UDP 10000-10099

## 学んだこと

- SIPは合図、RTPは音声。「鳴るのに声が聞こえない」はRTP側の問題
- NAT越しでは force_rport / rewrite_contact / rtp_symmetric が必要
- 内線パスワードは .env から生成し、GitHubには上げない

## セットアップ

1. `.env.example` を `.env` にコピーしてパスワードを変更
2. `bash make-config.sh` で config/pjsip.conf を生成
3. `docker compose up -d`（実機では apt の asterisk に設定を配置）
4. SIPアプリ（Linphone等）で内線1001を登録し、9999でエコーテスト

## 注意

- 5060をインターネットに公開しない（不正利用の標的になる）
- 生成された config/pjsip.conf と .env はコミットしない
