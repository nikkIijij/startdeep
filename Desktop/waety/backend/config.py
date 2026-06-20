from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    watsonx_api_key: str = ""
    watsonx_project_id: str = ""
    watsonx_url: str = "https://us-south.ml.cloud.ibm.com"
    watsonx_model: str = "ibm/granite-3-8b-instruct"
    host: str = "0.0.0.0"
    port: int = 8000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def granite_enabled(self) -> bool:
        return bool(self.watsonx_api_key and self.watsonx_project_id)


settings = Settings()
