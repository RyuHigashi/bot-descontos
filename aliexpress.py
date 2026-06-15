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


def build_product_url(product_id: str, source_type: int) -> str:
    return f"https://pt.aliexpress.com/i/{product_id}.html?sourceType={source_type}"


def build_cart_url(cart_url: str, source_type: int) -> str:
    parsed = urlparse(cart_url)
    params = parse_qs(parsed.query, keep_blank_values=True)
    extra = json.dumps({"channelInfo": {"sourceType": str(source_type)}})
    params["extraParams"] = [extra]
    new_query = urlencode(params, doseq=True)
    return urlunparse(parsed._replace(query=new_query))
