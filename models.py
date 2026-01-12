"""Data models for 2dehands.be scraper."""

import csv
import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Optional


@dataclass
class Listing:
    """Represents a single 2dehands.be listing."""

    title: str
    price: str
    description: str
    location: str
    listing_url: str
    category: str
    condition: str = ""
    shipping: str = ""
    seller_name: str = ""
    date_posted: str = ""
    scraped_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def to_dict(self) -> dict:
        """Convert listing to dictionary."""
        return asdict(self)


class ListingCollection:
    """Collection of listings with export capabilities."""

    def __init__(self):
        self.listings: list[Listing] = []
        self._seen_urls: set[str] = set()

    def add(self, listing: Listing) -> bool:
        """Add a listing if not already present. Returns True if added."""
        if listing.listing_url in self._seen_urls:
            return False
        self._seen_urls.add(listing.listing_url)
        self.listings.append(listing)
        return True

    def add_many(self, listings: list[Listing]) -> int:
        """Add multiple listings. Returns count of newly added."""
        count = 0
        for listing in listings:
            if self.add(listing):
                count += 1
        return count

    def __len__(self) -> int:
        return len(self.listings)

    def to_csv(self, filepath: str) -> None:
        """Export listings to CSV file."""
        if not self.listings:
            return

        fieldnames = [
            "title",
            "price",
            "description",
            "location",
            "listing_url",
            "category",
            "condition",
            "shipping",
            "seller_name",
            "date_posted",
            "scraped_at",
        ]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for listing in self.listings:
                writer.writerow(listing.to_dict())

    def to_json(self, filepath: str) -> None:
        """Export listings to JSON file."""
        data = [listing.to_dict() for listing in self.listings]
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
