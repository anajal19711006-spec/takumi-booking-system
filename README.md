# 美容室 匠 予約システム

FastAPI + React (Vite) による美容室「匠」の予約システムです。

## 構成
- `backend/`: FastAPI / SQLAlchemy API、PostgreSQL対応、SMTPメール通知
- `frontend/`: React + Vite の予約画面・管理画面
- `render.yaml`: Render Web Service / PostgreSQL のBlueprint
- `.github/workflows/deploy-pages.yml`: GitHub Pagesデプロイ

## デプロイ準備
1. このリポジトリにプロジェクト一式を配置します。
2. GitHub Settings → Pages → Source を GitHub Actions にします。
3. Render で Blueprint を作成し、`render.yaml` を適用します。
4. Render環境変数に `ADMIN_PASSWORD`、`CORS_ORIGINS`、`FRONTEND_URL`、SMTP関連値を設定します。
5. GitHub Actions Variables に `VITE_API_URL` としてRender API URLを登録します。

## 注意
- 管理者パスワード、JWT秘密鍵、SMTP認証情報は必ず本番用の値に変更してください。
- 営業時間・メニュー・料金・休業日・キャンセル規約・プライバシーポリシーは公開前に実店舗情報へ更新してください。
- Render無料PostgreSQLは永続運用向けではありません。実予約の受付前にバックアップ付きの有料DBを選択してください。
- メール送信失敗時も予約自体は保存される設計です。メール配信設定をテストしてから公開してください。

## 開発
Backend:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```
