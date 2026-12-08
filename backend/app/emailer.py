import logging,smtplib
from email.message import EmailMessage
from .config import settings
logger=logging.getLogger(__name__)
def send_email(to_address,subject,body):
    if not to_address or not all([settings.smtp_host,settings.smtp_username,settings.smtp_password,settings.mail_from]):
        logger.warning("メール設定未完了または宛先なし"); return False
    msg=EmailMessage(); msg["Subject"]=subject; msg["From"]=settings.mail_from; msg["To"]=to_address; msg.set_content(body)
    try:
        with smtplib.SMTP(settings.smtp_host,settings.smtp_port,timeout=20) as smtp:
            smtp.ehlo()
            if settings.smtp_use_tls: smtp.starttls(); smtp.ehlo()
            smtp.login(settings.smtp_username,settings.smtp_password); smtp.send_message(msg)
        return True
    except Exception: logger.exception("メール送信失敗"); return False
def notify_new_booking(b,service):
    when=b.start_at.strftime("%Y年%m月%d日 %H:%M")
    details=f"お名前：{b.customer_name}\nメニュー：{service}\n日時：{when}\n電話：{b.phone}\nメール：{b.email}\nご要望：{b.note or 'なし'}"
    send_email(settings.notification_email,"【匠】新しい予約が入りました",details)
    if b.email:
        url=f"{settings.frontend_url.rstrip('/')}/?cancel={b.cancel_token}"
        send_email(b.email,"【美容室 匠】ご予約を承りました",f"{b.customer_name} 様\n\nご予約ありがとうございます。\n{details}\n\n確認・キャンセル：{url}")
def notify_cancellation(b,service):
    details=f"お名前：{b.customer_name}\nメニュー：{service}\n日時：{b.start_at:%Y年%m月%d日 %H:%M}"
    send_email(settings.notification_email,"【匠】予約がキャンセルされました",details)
    send_email(b.email,"【美容室 匠】キャンセルを受け付けました",details)
