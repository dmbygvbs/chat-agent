from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    deepseek_vision_model: str = ""  # 为空表示当前模型不支持图片

    @property
    def vision_enabled(self) -> bool:
        return bool(self.deepseek_vision_model)

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
