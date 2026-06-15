import pytest
from unittest.mock import patch, MagicMock
from aliexpress import extract_product_id, build_product_url, build_cart_url, generate_affiliate_link, SOURCE_MOEDAS, SOURCE_SUPER, SOURCE_RELAMPAGO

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

def test_build_product_url_moedas():
    url = build_product_url("1005007058480412", SOURCE_MOEDAS)
    assert url == "https://pt.aliexpress.com/i/1005007058480412.html?sourceType=620"

def test_build_product_url_super():
    url = build_product_url("1005007058480412", SOURCE_SUPER)
    assert url == "https://pt.aliexpress.com/i/1005007058480412.html?sourceType=562"

def test_build_product_url_relampago():
    url = build_product_url("1005007058480412", SOURCE_RELAMPAGO)
    assert url == "https://pt.aliexpress.com/i/1005007058480412.html?sourceType=561"

def test_build_cart_url_adiciona_extra_params():
    cart_url = "https://www.aliexpress.com/p/trade/confirm.html?availableProductShopcartIds=81025630780072"
    result = build_cart_url(cart_url, SOURCE_MOEDAS)
    assert "extraParams" in result
    assert "620" in result

def test_build_cart_url_preserva_params_originais():
    cart_url = "https://www.aliexpress.com/p/trade/confirm.html?availableProductShopcartIds=81025630780072"
    result = build_cart_url(cart_url, SOURCE_MOEDAS)
    assert "availableProductShopcartIds" in result

@patch("aliexpress.requests.post")
def test_generate_affiliate_link_retorna_link(mock_post):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "aliexpress_affiliate_link_generate_response": {
            "resp_result": {
                "resp_code": 200,
                "resp_msg": "succeed",
                "result": {
                    "promotion_links": {
                        "promotion_link": [
                            {"promotion_link": "https://s.click.aliexpress.com/e/_test123"}
                        ]
                    }
                }
            }
        }
    }
    mock_post.return_value = mock_response
    result = generate_affiliate_link("https://pt.aliexpress.com/i/123.html?sourceType=620")
    assert result == "https://s.click.aliexpress.com/e/_test123"

@patch("aliexpress.requests.post")
def test_generate_affiliate_link_lanca_excecao_em_erro(mock_post):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "aliexpress_affiliate_link_generate_response": {
            "resp_result": {
                "resp_code": 500,
                "resp_msg": "internal error"
            }
        }
    }
    mock_post.return_value = mock_response
    with pytest.raises(Exception):
        generate_affiliate_link("https://pt.aliexpress.com/i/123.html?sourceType=620")

@patch("aliexpress.requests.post")
def test_generate_affiliate_link_usa_promotion_link_type(mock_post):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "aliexpress_affiliate_link_generate_response": {
            "resp_result": {
                "resp_code": 200,
                "resp_msg": "succeed",
                "result": {
                    "promotion_links": {
                        "promotion_link": [
                            {"promotion_link": "https://s.click.aliexpress.com/e/_short"}
                        ]
                    }
                }
            }
        }
    }
    mock_post.return_value = mock_response
    result = generate_affiliate_link("https://pt.aliexpress.com/i/123.html?sourceType=561", promotion_link_type=2)
    assert result == "https://s.click.aliexpress.com/e/_short"
    call_data = mock_post.call_args
    assert call_data.kwargs["params"]["promotion_link_type"] == "2"
