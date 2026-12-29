import os
import sys

from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader


def resource_path(relative_path: str) -> str:  # TODO: CHECK FOR PATH
    base_path: str = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)


load_dotenv(
    dotenv_path=resource_path(".envrc"),
    verbose=True,
)

jinjaenv = Environment(
    loader=FileSystemLoader("src/agentic_trading_system/prompts"))

INDIAN_STOCK_MARKET_API_KEY = os.getenv("INDIAN_STOCK_MARKET_API_KEY")
DEFAULT_LLM = os.getenv("DEFAULT_LLM") or "GEMINI"
DEFAULT_LLM_MODEL = os.getenv("DEFAULT_LLM_MODEL") or "gemini-3.8-flash"
DEFAULT_BROKER = os.getenv("DEFAULT_BROKER") or "UPSTOX"
DEFAULT_API_KEY = os.getenv("DEFAULT_API_KEY")
CREBRAS_API_KEY = os.getenv("CREBRAS_API_KEY")
CREBRAS_API_URL = os.getenv("CREBRAS_API_URL") or "https://api.cerebras.ai/v1"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
FREE_TIER_MODEL = True
MAX_TOKEN = os.getenv("MAX_TOKEN")
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL") or "https://api.groq.com/openai/v1"
