"""Page Object Model — 페이지별 객체 모음."""

from __future__ import annotations

from saucedemo_e2e.pages.cart_page import CartPage
from saucedemo_e2e.pages.checkout_page import CheckoutPage
from saucedemo_e2e.pages.inventory_page import InventoryPage
from saucedemo_e2e.pages.login_page import LoginPage

__all__ = ["CartPage", "CheckoutPage", "InventoryPage", "LoginPage"]
