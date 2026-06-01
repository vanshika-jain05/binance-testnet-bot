"""
Low-level Binance Futures Testnet REST client.

Handles:
  - HMAC-SHA256 request signing
  - HTTP requests with timeout & retry
  - Logging of every request and response
  - Structured API error parsing
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://demo-fapi.binance.com"

# Endpoints
EP_NEW_ORDER = "/fapi/v1/order"
EP_ACCOUNT   = "/fapi/v2/account"
EP_EXCHANGE_INFO = "/fapi/v1/exchangeInfo"


class BinanceAPIError(Exception):
    """Raised when Binance returns a non-2xx response or an error payload."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceClient:
    """
    Thin wrapper around the Binance Futures REST API.

    Parameters
    ----------
    api_key : str
        Your testnet API key.
    api_secret : str
        Your testnet API secret.
    timeout : int
        Request timeout in seconds (default: 10).
    recv_window : int
        Binance recvWindow in milliseconds (default: 5000).
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        timeout: int = 10,
        recv_window: int = 5000,
    ):
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self.recv_window = recv_window
        self.session = self._build_session()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _build_session(self) -> requests.Session:
        session = requests.Session()
        session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "DELETE"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        return session

    def _sign(self, params: dict) -> dict:
        """Add timestamp, recvWindow, and HMAC signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = self.recv_window
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _handle_response(self, response: requests.Response) -> Any:
        """Parse response JSON and raise BinanceAPIError on failure."""
        logger.debug(
            "HTTP %s %s → status=%s body=%s",
            response.request.method,
            response.url,
            response.status_code,
            response.text[:500],
        )
        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            return response.text

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        if not response.ok:
            raise BinanceAPIError(response.status_code, response.text[:300])

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_exchange_info(self) -> dict:
        """Fetch exchange info (public, no signature required)."""
        url = BASE_URL + EP_EXCHANGE_INFO
        logger.info("GET exchangeInfo")
        resp = self.session.get(url, timeout=self.timeout)
        return self._handle_response(resp)

    def get_account(self) -> dict:
        """Fetch account details (signed)."""
        params = self._sign({})
        url = BASE_URL + EP_ACCOUNT
        logger.info("GET account")
        resp = self.session.get(url, params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def place_order(self, **kwargs) -> dict:
        """
        Place a futures order.

        Keyword args are passed directly as Binance order parameters.
        Required by Binance: symbol, side, type, quantity.
        Optional: price, timeInForce, stopPrice, etc.
        """
        params = self._sign(dict(kwargs))
        url = BASE_URL + EP_NEW_ORDER

        # Log request (mask nothing sensitive here – params go to log file only)
        logger.info(
            "POST newOrder | params=%s",
            {k: v for k, v in params.items() if k != "signature"},
        )

        try:
            resp = self.session.post(
                url,
                data=params,
                timeout=self.timeout,
            )
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error: %s", exc)
            raise
        except requests.exceptions.Timeout:
            logger.error("Request timed out after %s seconds", self.timeout)
            raise

        result = self._handle_response(resp)
        logger.info("Order response: %s", result)
        return result
