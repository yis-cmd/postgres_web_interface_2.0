from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel

class DatabaseSettings(BaseModel):
    name:str = ''
    username:str = ''
    password:str = ''
    host:str = ''

class ServerConfig(BaseModel):
    host:str = ''
    port:int = 0

class Settings(BaseSettings):
    server:ServerConfig = ServerConfig()
    db:DatabaseSettings = DatabaseSettings()

    model_config = SettingsConfigDict(
        env_file='.env',
        extra='ignore',
        env_file_encoding='utf-8',
        env_nested_delimiter='__'
        )