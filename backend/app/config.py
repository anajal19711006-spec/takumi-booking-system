from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    database_url:str="sqlite:///./takumi.db"
    admin_username:str="admin"
    admin_password:str="change-this-password"
    jwt_secret:str="change-this-to-a-long-random-secret"
    cors_origins:str="http://localhost:5173"
    business_open:str="09:00"
    business_close:str="19:00"
    slot_interval_minutes:int=30
    smtp_host:str=""
    smtp_port:int=587
    smtp_username:str=""
    smtp_password:str=""
    smtp_use_tls:bool=True
    mail_from:str=""
    notification_email:str=""
    frontend_url:str="http://localhost:5173"
    model_config=SettingsConfigDict(env_file=".env",extra="ignore")
    @property
    def allowed_origins(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]
settings=Settings()
