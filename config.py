import json
from pydantic import BaseModel, ValidationError
from pathlib import Path

class AppConfig(BaseModel):
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    MONGO_URI: str
    DB_NAME: str

def load_config() -> AppConfig:
    """Loads configuration from config.json and validates it."""
    config_path = Path(__file__).parent / "config.json"
    if not config_path.exists():
        raise FileNotFoundError("config.json not found. Please create it.")
    
    with open(config_path) as f:
        config_data = json.load(f)
        
    try:
        return AppConfig(**config_data)
    except ValidationError as e:
        print("Error: Configuration validation failed.")
        print(e)
        exit(1)

# Load the config once on startup
config = load_config()