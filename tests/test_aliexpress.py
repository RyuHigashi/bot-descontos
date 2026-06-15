import pytest
from unittest.mock import patch, MagicMock
from aliexpress import extract_product_id

def test_extrai_id_de_url_item():
    url = "https://pt.aliexpress.com/item/1005007058480412.html"
    assert extract_product_id(url) == "1005007058480412"

def test_extrai_id_de_url_i():
    url = "https://pt.aliexpress.com/i/1005007058480412.html"
    assert extract_product_id(url) == "1005007058480412"

def test_extrai_id_com_parametros():
    url = "https://pt.aliexpress.com/item/1005007058480412.html?spm=a2g0o.tm1000063464.d0.d0"
    assert extract_product_id(url) == "1005007058480412"

def test_retorna_none_para_link_invalido():
    assert extract_product_id("https://google.com") is None

def test_retorna_none_para_string_vazia():
    assert extract_product_id("") is None
