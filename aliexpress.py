import re
import hashlib
import hmac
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


def _sign(params: dict, secret: str) -> str:
    sorted_params = sorted(params.items())
    sign_str = "".join(f"{k}{v}" for k, v in sorted_params)
    return hmac.new(secret.encode("utf-8"), sign_str.encode("utf-8"), hashlib.sha256).hexdigest().upper()


def generate_affiliate_link(url: str, promotion_link_type: int = 0) -> str:
    params = {
        "app_key": APP_KEY,
        "method": "aliexpress.affiliate.link.generate",
        "sign_method": "sha256",
        "timestamp": str(int(time.time() * 1000)),
        "source_values": url,
        "promotion_link_type": str(promotion_link_type),
        "tracking_id": TRACKING_ID,
    }
    params["sign"] = _sign(params, APP_SECRET)

    response = requests.post(API_ENDPOINT, data=params)
    data = response.json()

    resp = data["aliexpress_affiliate_link_generate_response"]["resp_result"]
    if resp["resp_code"] != 200:
        raise Exception(f"API error: {resp.get('resp_msg', 'unknown')}")

    link_entry = resp["result"]["promotion_links"]["promotion_link"][0]
    if "promotion_link" not in link_entry:
        raise Exception(link_entry.get("message", "link não disponível"))
    return link_entry["promotion_link"]
