import numpy as np
from shapely.geometry import Point, mapping

class GeospatialAgent:
    """Agent for spatial analysis: NDVI change detection and fire overlap."""
    
    def process_satellite_findings(self, current_data, historical_data=None):
        """Compares current vs historical data to find vegetation loss/gain."""
        
        # Historical fallback - usually 5-10 years ago baseline
        hist_ndvi = historical_data.get('ndvi_mean') if historical_data else 0.82
        curr_ndvi = current_data.get('ndvi_mean')
        
        change = curr_ndvi - hist_ndvi
        is_consistent = change > -0.1 # Tolerance for seasonal variation
        
        return {
            "ndvi_change": round(change, 4),
            "land_use_consistency": is_consistent,
            "findings": "Vegetation is stable." if is_consistent else "Alert: Significant vegetation loss detected vs baseline."
        }

    def analyze_fire_risk(self, fire_data):
        """Evaluates fire impact on the project area."""
        count = fire_data.get('fire_count', 0)
        
        severity = "Low"
        if count > 0:
            severity = "Medium" if count < 5 else "High"
            
        return {
            "fire_severity": severity,
            "impact_summary": f"{count} fire detections in vicinity." if count > 0 else "No fire detected in vicinity."
        }
