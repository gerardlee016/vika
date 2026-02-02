import os
from dotenv import load_dotenv
from typing import Dict, Any

class Config:
    def __init__(self):
        load_dotenv()
        self.database_url = os.getenv("DATABASE_URL", "sqlite:///./chemistry_platform.db")
        self.model_path = os.getenv("MODEL_PATH", "models/pretrained/")
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.api_host = os.getenv("API_HOST", "0.0.0.0")
        self.api_port = int(os.getenv("API_PORT", "8000"))
        self.max_parallel_experiments = int(os.getenv("MAX_PARALLEL_EXPERIMENTS", "5"))
        self.simulation_timeout = int(os.getenv("SIMULATION_TIMEOUT", "300"))
    
    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "database_url": self.database_url,
            "model_path": self.model_path,
            "log_level": self.log_level,
            "api_host": self.api_host,
            "api_port": self.api_port,
            "max_parallel_experiments": self.max_parallel_experiments,
            "simulation_timeout": self.simulation_timeout
        }

config = Config()