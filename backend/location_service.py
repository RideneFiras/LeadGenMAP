from typing import List, Dict
import json
import os

# Using a simplified approach for now to ensure reliability
# In a real app, this could use a library or a complete JSON database
class LocationService:
    @staticmethod
    def get_countries() -> List[Dict[str, str]]:
        # Mocking some countries for now
        # Ideally we'd use 'countrystatecity-countries'
        return [
            {"name": "Tunisia", "iso": "TN"},
            {"name": "France", "iso": "FR"},
            {"name": "United States", "iso": "US"},
            {"name": "United Kingdom", "iso": "GB"},
            {"name": "Germany", "iso": "DE"},
            {"name": "Italy", "iso": "IT"},
            {"name": "Spain", "iso": "ES"},
            {"name": "Canada", "iso": "CA"},
        ]

    @staticmethod
    def get_states(country_iso: str) -> List[Dict[str, str]]:
        if country_iso == "TN":
            return [
                {"name": "Tunis", "iso": "TUN"},
                {"name": "Sousse", "iso": "SOU"},
                {"name": "Monastir", "iso": "MON"},
                {"name": "Nabeul", "iso": "NAB"},
                {"name": "Djerba", "iso": "DJE"},
            ]
        return []

    @staticmethod
    def get_cities(state_iso: str) -> List[str]:
        if state_iso == "TUN":
            return ["Tunis", "La Marsa", "Carthage", "Sidi Bou Said"]
        return []
