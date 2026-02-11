from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class LeadBase(BaseModel):
    id: str
    title: str
    address: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phoneNumber: Optional[str] = None
    website: Optional[str] = None
    rating: Optional[float] = None
    ratingCount: Optional[int] = None
    thumbnailUrl: Optional[str] = None
    description: Optional[str] = None
    types: Optional[List[str]] = None
    country: str
    state: Optional[str] = None
    city: Optional[str] = None
    status: str = "new"
    note: str = ""

class LeadUpdate(BaseModel):
    status: Optional[str] = None
    note: Optional[str] = None

class LeadResponse(LeadBase):
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True

class SearchRequest(BaseModel):
    place_type: str # e.g. "restaurant"
    phrase: str # e.g. "with a pool"
    lat: float
    lng: float
    zoom: int = 15
    pages: int = Field(default=1, ge=1, le=10)

class LocationItem(BaseModel):
    name: str
    iso: str

class LocationsResponse(BaseModel):
    countries: List[LocationItem]
    states: List[LocationItem] = []
    cities: List[str] = []
