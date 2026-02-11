from sqlalchemy import Column, Integer, String, Float, Text, JSON, DateTime
from datetime import datetime
from database import Base

class Lead(Base):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, index=True) # Google Place ID
    title = Column(String, index=True)
    address = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    phoneNumber = Column(String, nullable=True)
    website = Column(String, nullable=True)
    rating = Column(Float, nullable=True)
    ratingCount = Column(Integer, nullable=True)
    thumbnailUrl = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    types = Column(JSON, nullable=True) # Stored as JSON list
    
    # Location Metadata
    country = Column(String, index=True)
    state = Column(String, index=True, nullable=True)
    city = Column(String, index=True, nullable=True)
    
    # Business Logic
    status = Column(String, default="new") # new, contacted, interested, etc.
    note = Column(Text, default="")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
