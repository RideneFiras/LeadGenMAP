import os
import requests
import json
import time # For rate limiting
from typing import List, Dict, Optional, Any
from models import Lead

SERPER_API_KEY = os.getenv("SERPER_API_KEY")
SERPER_MAPS_URL = "https://google.serper.dev/maps"

class SerperService:
    @staticmethod
    def search(place_type: str, phrase: str, lat: float, lng: float, zoom: int, pages: int = 1) -> List[Dict]:
        if not SERPER_API_KEY:
            raise ValueError("SERPER_API_KEY is not set")
            
        headers = {
            "X-API-KEY": SERPER_API_KEY,
            "Content-Type": "application/json"
        }

        all_places = []
        
        # Construct the query
        query = f"{place_type} {phrase}".strip()
        
        # Construct ll parameter
        ll = f"@{lat},{lng},{zoom}z"

        for page in range(pages):
            payload = json.dumps({
                "q": query,
                "ll": ll,
                "type": "search",
                "engine": "google_maps",
                "num": 20,
                "start": page * 20
            })
            
            try:
                response = requests.post(SERPER_MAPS_URL, data=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                
                if "places" in data:
                    all_places.extend(data["places"])
                else:
                    break # No more results
                    
            except Exception as e:
                print(f"Error fetching from Serper: {e}")
                # Continue to next page or break? Let's continue.
        
        return all_places

    @staticmethod
    def filter_by_type(place: Dict[str, Any], target_type: Optional[str]) -> bool:
        if not target_type:
            return True
            
        # target_type should be something like "restaurant", "hotel", "gym"
        # as per Google Maps labels
        main_type = place.get("type", "").lower()
        all_types = [t.lower() for t in place.get("types", [])]
        
        # Check if target_type is in main type or types list
        if target_type.lower() in main_type or any(target_type.lower() in t for t in all_types):
            return True
            
        # Specific exclusion logic: if we search for "guest house", excludes "hotel" unless it's specifically a guest house
        if target_type.lower() == "guest house" and "hotel" in main_type:
             # Look for guest house keywords
             keywords = ["guest house", "maison d'hôte", "bed & breakfast"]
             if not any(k in main_type or any(k in t for t in all_types) for k in keywords):
                 return False
                 
        return False

    @staticmethod
    def parse_to_lead(place: Dict[str, Any], country: str = "Unknown", state: str = None, city: str = None) -> Lead:
        return Lead(
            id=place.get("placeId", "unknown"),
            title=place.get("title", "Unknown Request"),
            address=place.get("address", ""),
            latitude=place.get("latitude"),
            longitude=place.get("longitude"),
            phoneNumber=place.get("phoneNumber"),
            website=place.get("website"),
            rating=place.get("rating"),
            ratingCount=place.get("ratingCount"),
            thumbnailUrl=place.get("thumbnailUrl"),
            description=place.get("description"),
            types=place.get("types", []),
            country=country,
            state=state,
            city=city,
            status="new",
            note=""
        )
