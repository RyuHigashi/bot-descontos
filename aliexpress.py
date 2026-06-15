import re
import hashlib
import time
import json
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

import requests
from dotenv import load_dotenv
import os

load_dotenv()

APP_KEY = os.getenv("ALI_APP_KEY")
APP_SECRET = os.getenv("ALI_APP_SECRET")
TRACKING_ID = os.getenv("ALI_TRACKING_ID")
API_ENDPOINT = "https://api-sg.aliexpress.com/sync"

SOURCE_MOEDAS = 620
SOURCE_SUPER = 562
SOURCE_RELAMPAGO = 561


def extract_product_id(url: str) -> str | None:
    match = re.search(r"/(?:item|i)/(\d+)\.html", url)
    return match.group(1) if match else None
