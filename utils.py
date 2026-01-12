"""Utility functions for 2dehands.be scraper."""

import re
from urllib.parse import urljoin

from config import BASE_URL


def clean_text(text: str | None) -> str:
    """Clean and normalize text content."""
    if not text:
        return ""
    # Remove extra whitespace and newlines
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_price(text: str) -> str:
    """Extract price from text content."""
    if not text:
        return ""
    text = clean_text(text)
    # Match Euro prices like "€ 249,00" or "€249"
    price_match = re.search(r"€\s*[\d.,]+", text)
    if price_match:
        return price_match.group(0)
    # Check for special price indicators
    lower_text = text.lower()
    if "bieden" in lower_text:
        return "Bieden"
    if "gratis" in lower_text:
        return "Gratis"
    if "zie omschrijving" in lower_text:
        return "Zie omschrijving"
    if "n.o.t.k" in lower_text or "notk" in lower_text:
        return "N.o.t.k."
    return text


def extract_condition(attributes: list[str]) -> str:
    """Extract condition from attribute list."""
    condition_keywords = [
        "nieuw",
        "gebruikt",
        "zo goed als nieuw",
        "refurbished",
        "beschadigd",
    ]
    for attr in attributes:
        attr_lower = attr.lower()
        for keyword in condition_keywords:
            if keyword in attr_lower:
                return attr.strip()
    return ""


def extract_shipping(attributes: list[str]) -> str:
    """Extract shipping info from attribute list."""
    shipping_keywords = ["verzenden", "ophalen", "levering"]
    for attr in attributes:
        attr_lower = attr.lower()
        for keyword in shipping_keywords:
            if keyword in attr_lower:
                return attr.strip()
    return ""


def extract_date(text: str) -> str:
    """Extract and normalize posting date."""
    if not text:
        return ""
    text = clean_text(text)
    # Common date formats on 2dehands.be
    if "vandaag" in text.lower():
        return "Vandaag"
    if "gisteren" in text.lower():
        return "Gisteren"
    # Match dates like "12 jan" or "12 januari"
    date_match = re.search(r"\d{1,2}\s+\w+", text)
    if date_match:
        return date_match.group(0)
    return text


def build_listing_url(href: str) -> str:
    """Build full listing URL from href."""
    if not href:
        return ""
    # Remove query parameters (tracking data)
    if "?" in href:
        href = href.split("?")[0]
    if href.startswith("http"):
        return href
    return urljoin(BASE_URL, href)


def build_category_url(category: str, page: int = 1) -> str:
    """Build category page URL with pagination."""
    if page <= 1:
        return f"{BASE_URL}/l/{category}/"
    return f"{BASE_URL}/l/{category}/p/{page}/"


def parse_listing_text(inner_text: str) -> dict:
    """Parse listing inner text to extract structured data."""
    result = {
        "description": "",
        "condition": "",
        "shipping": "",
        "seller_name": "",
        "date_posted": "",
    }

    if not inner_text:
        return result

    lines = [line.strip() for line in inner_text.split("\n") if line.strip()]

    # Common patterns in listing text
    condition_keywords = [
        "nieuw",
        "gebruikt",
        "zo goed als nieuw",
        "refurbished",
    ]
    shipping_keywords = ["verzenden", "ophalen", "levering"]
    date_keywords = ["vandaag", "gisteren"]

    for line in lines:
        line_lower = line.lower()

        # Skip price lines
        if line.startswith("€") or "€" in line:
            continue

        # Check for condition
        if not result["condition"]:
            for keyword in condition_keywords:
                if keyword in line_lower and len(line) < 30:
                    result["condition"] = line
                    break

        # Check for shipping
        if not result["shipping"]:
            for keyword in shipping_keywords:
                if keyword in line_lower and len(line) < 30:
                    result["shipping"] = line
                    break

        # Check for date
        if not result["date_posted"]:
            for keyword in date_keywords:
                if keyword in line_lower:
                    result["date_posted"] = line
                    break
            # Also match date patterns like "12 jan"
            if not result["date_posted"] and re.match(r"^\d{1,2}\s+\w{3,}$", line):
                result["date_posted"] = line

    # Description is typically the second line (after title)
    if len(lines) > 1 and not lines[1].startswith("€"):
        result["description"] = lines[1][:200]  # Limit description length

    return result
