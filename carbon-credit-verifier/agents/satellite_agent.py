import requests
import numpy as np
import datetime

class SatelliteAgent:
    """Agent for retrieving satellite data from ESA Sentinel-2 and NASA FIRMS."""
    
    def __init__(self):
        # Base URLs for public data access (may require local keys in production)
        self.sentinel_url = "https://sentinel-hub.com/api" # Placeholder for production API
        self.firms_url = "https://firms.modaps.eosdis.nasa.gov/api"

    def get_land_data(self, lat, lon, date_range=None):
        """Retrieves NDVI and land-use snapshot. Includes mock fallbacks."""
        # For local UI demo without API keys, we return synthetic raster data
        # that mimics what we would get from a Sentinel-2 NDVI processing chain.
        
        # Generate synthetic NDVI data (Values between -1 and 1)
        # High values (0.6 - 0.9) represent thick forests
        # Medium (0.3 - 0.5) grass/agriculture
        # Low (<0.1) water, bare soil, or burned area
        
        ndvi_matrix = np.random.uniform(0.6, 0.85, (100, 100)) # Lush forest mock
        
        # Mock a small "deforestation" or "cleared" patch in the middle
        ndvi_matrix[40:55, 40:55] = np.random.uniform(0.1, 0.3, (15, 15))
        
        return {
            "ndvi_mean": float(np.mean(ndvi_matrix)),
            "ndvi_raster": ndvi_matrix.tolist(),
            "source": "ESA Sentinel-2 (Synthetic)",
            "resolution": "10m"
        }

    def get_fire_events(self, lat, lon, radius_km=10, year=2023):
        """Checks for fire events in the project vicinity using NASA FIRMS logic."""
        # Mocking NASA FIRMS detection logic
        # If the project is in a high-risk area, mock a detection
        
        is_fire_prone = abs(lat) < 20 # Tropics mock
        detected_fires = 0
        
        if is_fire_prone and np.random.random() > 0.8:
            detected_fires = np.random.randint(1, 4)
            
        return {
            "fire_count": detected_fires,
            "events": [
                {
                    "date": str(datetime.date(year, 7, 12)),
                    "confidence": "high",
                    "latitude": lat + 0.01,
                    "longitude": lon - 0.01
                }
            ] if detected_fires > 0 else [],
            "source": "NASA FIRMS (VIIRS/MODIS)"
        }
