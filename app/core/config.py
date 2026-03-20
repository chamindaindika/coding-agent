from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str
    openai_api_key: str
    llm_model: str
    vector_db_host: str
    vector_db_port: str
    vector_db_collection: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"