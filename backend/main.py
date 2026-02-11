import os
from dotenv import load_dotenv

load_dotenv()

import io
import pandas as pd
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime

from database import engine, Base, get_db
from models import Lead
from schemas import LeadBase, LeadUpdate, LeadResponse, SearchRequest, LocationsResponse
from serper_service import SerperService
from location_service import LocationService
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serves static files from the "frontend" directory
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

@app.get("/")
async def read_index():
    return FileResponse("../frontend/index.html")

@app.get("/{filename}.html")
async def read_html(filename: str):
    return FileResponse(f"../frontend/{filename}.html")

@app.get("/{filename}.css")
async def read_css(filename: str):
    return FileResponse(f"../frontend/{filename}.css")

@app.get("/{filename}.js")
async def read_js(filename: str):
    return FileResponse(f"../frontend/{filename}.js")

# --- Endpoints ---

@app.get("/api")
def read_root():
    return {"message": "Welcome to Universal Lead Generator API"}

@app.get("/locations", response_model=LocationsResponse)
def get_locations(country_iso: Optional[str] = None, state_iso: Optional[str] = None):
    countries = LocationService.get_countries()
    states = []
    cities = []
    
    if country_iso:
        states = LocationService.get_states(country_iso)
    if state_iso:
        cities = LocationService.get_cities(state_iso)
        
    return {
        "countries": countries,
        "states": states,
        "cities": cities
    }

@app.get("/leads", response_model=List[LeadResponse])
def get_leads(db: Session = Depends(get_db), status: Optional[str] = None):
    query = db.query(Lead)
    if status:
        query = query.filter(Lead.status == status)
    return query.all()

@app.patch("/leads/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: str, lead_update: LeadUpdate, db: Session = Depends(get_db)):
    db_lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not db_lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    update_data = lead_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_lead, key, value)
    
    db_lead.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_lead)
    return db_lead

@app.post("/search", response_model=List[LeadResponse])
def search_leads(request: SearchRequest, db: Session = Depends(get_db)):
    results_added = 0
    query_str = f"{request.place_type} {request.phrase}"
    
    # Call Serper Service
    # Note: Service now handles pagination internally and returns a list of dicts (places)
    places = SerperService.search(
        place_type=request.place_type,
        phrase=request.phrase,
        lat=request.lat,
        lng=request.lng,
        zoom=request.zoom,
        pages=request.pages
    )
    
    for place in places:
        # Check if duplicate
        if db.query(Lead).filter(Lead.id == place["placeId"]).first():
            continue
            
        # Filter by type (extra safety)
        if not SerperService.filter_by_type(place, request.place_type):
            continue
            
        # Create Lead
        # Since we search by coordinates, we don't have explicit country/state/city from request
        # We try to extract them from the address or leave them generic
        # You could use a geocoding library here if needed, but for now we'll rely on the address string
        
        new_lead = SerperService.parse_to_lead(
            place, 
            country="Unknown", # TODO: Extract from address if possible
            state=None, 
            city=None
        )
        db.add(new_lead)
        results_added += 1
        
    db.commit()
        
    return [] # We return empty list as we just populate DB, user will fetch /leads

@app.get("/export/csv")
def export_csv(db: Session = Depends(get_db)):
    leads = db.query(Lead).all()
    df = pd.DataFrame([l.__dict__ for l in leads])
    # Cleanup df (remove sqlalchemy state internal)
    if "_sa_instance_state" in df.columns:
        df = df.drop(columns=["_sa_instance_state"])
        
    output = io.StringIO()
    df.to_csv(output, index=False)
    
    from fastapi.responses import StreamingResponse
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=leads_export.csv"}
    )

@app.post("/import/csv")
async def import_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    df = pd.read_csv(io.BytesIO(contents))
    
    added_count = 0
    updated_count = 0
    
    for _, row in df.iterrows():
        # Check if lead exists
        db_lead = db.query(Lead).filter(Lead.id == str(row['id'])).first()
        if db_lead:
            # Update
            db_lead.status = row.get('status', db_lead.status)
            db_lead.note = row.get('note', db_lead.note)
            updated_count += 1
        else:
            # Create
            new_lead = Lead(
                id=str(row['id']),
                title=row['title'],
                address=row['address'],
                latitude=row.get('latitude'),
                longitude=row.get('longitude'),
                phoneNumber=row.get('phoneNumber'),
                website=row.get('website'),
                country=row.get('country', "Unknown")
            )
            db.add(new_lead)
            added_count += 1
            
    db.commit()
    return {"added": added_count, "updated": updated_count}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
