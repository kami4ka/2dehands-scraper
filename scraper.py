"""2dehands.be scraper using ScrapingAnt API."""

import logging
import os
import time
from typing import Optional
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup

from config import (
    BASE_URL,
    CATEGORIES,
    SCRAPINGANT_CONFIG,
    SELECTORS,
)
from models import Listing, ListingCollection
from utils import (
    build_category_url,
    build_listing_url,
    clean_text,
    extract_price,
    parse_listing_text,
)

logger = logging.getLogger(__name__)


class TwedehandsScraper:
    """Scraper for 2dehands.be using ScrapingAnt API."""

    SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"

    def __init__(self, api_key: Optional[str] = None):
        """Initialize scraper with ScrapingAnt API key."""
        self.api_key = api_key or os.environ.get("SCRAPINGANT_API_KEY")
        if not self.api_key:
            raise ValueError(
                "ScrapingAnt API key required. Set SCRAPINGANT_API_KEY environment variable."
            )
        self.collection = ListingCollection()

    def _build_api_url(self, target_url: str) -> str:
        """Build ScrapingAnt API URL with parameters."""
        params = {
            "url": target_url,
            "x-api-key": self.api_key,
            "browser": "true",
            "wait_for_selector": SCRAPINGANT_CONFIG["wait_for_selector"],
            "return_page_source": "true",
            "proxy_country": SCRAPINGANT_CONFIG["proxy_country"],
            "proxy_type": "residential",
        }
        return f"{self.SCRAPINGANT_API_URL}?{urlencode(params)}"

    def _fetch_page(self, url: str) -> Optional[str]:
        """Fetch page content using ScrapingAnt API."""
        api_url = self._build_api_url(url)

        try:
            logger.info(f"Fetching: {url}")
            response = requests.get(api_url, timeout=120)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
            return None

    def _parse_listings(self, html: str, category: str) -> list[Listing]:
        """Parse listings from HTML content."""
        soup = BeautifulSoup(html, "lxml")
        listings = []

        # Find all listing containers
        containers = soup.select(SELECTORS["listing_container"])
        logger.info(f"Found {len(containers)} listing containers")

        for container in containers:
            try:
                listing = self._parse_single_listing(container, category)
                if listing:
                    listings.append(listing)
            except Exception as e:
                logger.warning(f"Failed to parse listing: {e}")
                continue

        return listings

    def _parse_single_listing(
        self, container: BeautifulSoup, category: str
    ) -> Optional[Listing]:
        """Parse a single listing container."""
        # Extract link and URL
        link_elem = container.select_one(SELECTORS["listing_link"])
        if not link_elem:
            return None

        href = link_elem.get("href", "")
        listing_url = build_listing_url(href)
        if not listing_url or "/v/" not in listing_url:
            return None

        # Extract title
        title_elem = container.select_one(SELECTORS["title"])
        title = clean_text(title_elem.get_text()) if title_elem else ""
        if not title:
            return None

        # Extract price
        price_elem = container.select_one(SELECTORS["price"])
        price = extract_price(price_elem.get_text()) if price_elem else ""

        # Extract description
        desc_elem = container.select_one(SELECTORS["description"])
        description = clean_text(desc_elem.get_text()) if desc_elem else ""

        # Extract location
        location_elem = container.select_one(SELECTORS["location"])
        location = clean_text(location_elem.get_text()) if location_elem else ""

        # Extract date
        date_elem = container.select_one(SELECTORS["date"])
        date_posted = clean_text(date_elem.get_text()) if date_elem else ""

        # Extract seller name
        seller_elem = container.select_one(SELECTORS["seller_name"])
        seller_name = clean_text(seller_elem.get_text()) if seller_elem else ""

        # Extract attributes (condition, shipping)
        attribute_elems = container.select(SELECTORS["attributes"])
        attributes = [clean_text(a.get_text()) for a in attribute_elems]

        # Parse additional info from inner text if needed
        inner_text = container.get_text()
        parsed = parse_listing_text(inner_text)

        # Use parsed values as fallbacks
        if not description:
            description = parsed.get("description", "")
        if not date_posted:
            date_posted = parsed.get("date_posted", "")

        # Extract condition and shipping from attributes
        condition = ""
        shipping = ""
        condition_keywords = ["nieuw", "gebruikt", "refurbished", "zo goed als nieuw"]
        shipping_keywords = ["verzenden", "ophalen"]

        for attr in attributes:
            attr_lower = attr.lower()
            if not condition:
                for kw in condition_keywords:
                    if kw in attr_lower:
                        condition = attr
                        break
            if not shipping:
                for kw in shipping_keywords:
                    if kw in attr_lower:
                        shipping = attr
                        break

        # Also check inner text for condition/shipping
        if not condition:
            condition = parsed.get("condition", "")
        if not shipping:
            shipping = parsed.get("shipping", "")

        # Get category display name
        category_name = CATEGORIES.get(category, category)

        return Listing(
            title=title,
            price=price,
            description=description[:500],  # Limit description length
            location=location,
            listing_url=listing_url,
            category=category_name,
            condition=condition,
            shipping=shipping,
            seller_name=seller_name,
            date_posted=date_posted,
        )

    def scrape_category(self, category: str, max_pages: int = 1) -> int:
        """Scrape a single category for specified number of pages."""
        total_added = 0

        for page in range(1, max_pages + 1):
            url = build_category_url(category, page)
            html = self._fetch_page(url)

            if not html:
                logger.warning(f"No content for {category} page {page}")
                break

            listings = self._parse_listings(html, category)
            added = self.collection.add_many(listings)
            total_added += added

            logger.info(
                f"Category '{category}' page {page}: "
                f"found {len(listings)}, added {added} new listings"
            )

            # If no listings found, stop pagination
            if not listings:
                logger.info(f"No more listings for {category}")
                break

            # Rate limiting between pages
            if page < max_pages:
                time.sleep(2)

        return total_added

    def scrape_categories(
        self, categories: list[str], max_pages: int = 1
    ) -> ListingCollection:
        """Scrape multiple categories."""
        for category in categories:
            if category not in CATEGORIES:
                logger.warning(f"Unknown category: {category}")
                continue

            self.scrape_category(category, max_pages)
            time.sleep(2)  # Rate limiting between categories

        logger.info(f"Total unique listings collected: {len(self.collection)}")
        return self.collection
