# 美容室 匠（TAKUMI）予約システム

React + Vite の予約画面と FastAPI の予約 API で構成する、美容師1名向けの予約システムです。

## 主な機能
- メニュー・日付・空き時間を選択して予約
- 施術時間を考慮した予約枠の重複防止
- お客様への予約受付・キャンセル確認メール
- サロン管理者への予約・キャンセル通知メール
- 専用リンクからの予約キャンセル
- 管理者ログイン、予約一覧、状態変更

## GitHub Pages
Settings → Pages → Build and deployment → Source を GitHub Actions にします。Actions Variables に `VITE_API_URL` を追加し、Render API URLを設定してください。
公開URL: https://anajal19711006-spec.github.io/takumi-booking-system/

## Render
New → Blueprint からこのリポジトリを選び、`render.yaml` を適用します。Web ServiceのEnvironmentに `ADMIN_PASSWORD`、`CORS_ORIGINS`、`FRONTEND_URL`、`SMTP_HOST`、`SMTP_PORT`、`SMTP_USERNAME`、`SMTP_PASSWORD`、`MAIL_FROM`、`NOTIFICATION_EMAIL` を設定してください。
SMTP資格情報はRenderのEnvironmentだけに登録し、GitHubへcommitしないでください。

**注意:** Render Free Postgresは30日で期限切れとなり、バックアップもありません。実際の予約受付開始前に有料DBへ切り替えてください。

## ローカル起動
Backend: `cd backend` → `pip install -r requirements.txt` → `uvicorn app.main:app --reload --port 8000`

Frontend: `cd frontend` → `npm install` → `npm run dev`

## 公開前の必須作業
実際のメニュー料金・施術時間・営業時間・休業日、キャンセル規約、プライバシーポリシーを確認・更新してください。管理者パスワードとSMTP情報も必ず設定してください。
