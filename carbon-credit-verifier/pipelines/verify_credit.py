import datetime
from agents.registry_agent import RegistryAgent
from agents.satellite_agent import SatelliteAgent
from agents.geospatial_agent import GeospatialAgent
from agents.methodology_agent import MethodologyAgent
from agents.knowledge_agent import KnowledgeAgent

class VerificationPipeline:
    """Master orchestrator for the Carbon Credit Verification process."""
    
    def __init__(self):
        self.registry_agent = RegistryAgent()
        self.satellite_agent = SatelliteAgent()
        self.geospatial_agent = GeospatialAgent()
        self.methodology_agent = MethodologyAgent()
        self.knowledge_agent = KnowledgeAgent()

    def run(self, project_id, registry="Verra"):
        """Executes the full verification flow."""
        # 1. Fetch Metadata
        metadata = self.registry_agent.fetch_project_metadata(project_id, registry)
        if "error" in metadata:
            return {"error": metadata["error"]}

        # 2. Get Latitude/Longitude
        lat = metadata['location']['latitude']
        lon = metadata['location']['longitude']

        # 3. Retrieve Satellite Data (Sentinel-2, FIRMS)
        satellite_data = self.satellite_agent.get_land_data(lat, lon)
        fire_data = self.satellite_agent.get_fire_events(lat, lon)

        # 4. Perform Geospatial Analysis
        geo_results = self.geospatial_agent.process_satellite_findings(satellite_data)
        fire_results = self.geospatial_agent.analyze_fire_risk(fire_data)

        # 5. Methodolgy Check
        method_results = self.methodology_agent.validate(metadata)

        # 6. Synthesize Final Report
        final_confidence = (method_results['confidence_score'] + (100 if geo_results['land_use_consistency'] else 50)) / 2
        
        all_flags = method_results['flags']
        if not geo_results['land_use_consistency']:
            all_flags.append({
                "severity": "Critical",
                "description": "Satellite NDVI indicates major vegetation loss not accounted for in registry metadata.",
                "source": "Satellite Verification"
            })
        if fire_data['fire_count'] > 0:
            all_flags.append({
                "severity": "Medium",
                "description": f"Recent fire detection ({fire_data['fire_count']} points) within 10km radius.",
                "source": "NASA FIRMS"
            })

        report = {
            "project_id": project_id,
            "project_name": metadata['name'],
            "timestamp": str(datetime.datetime.now()),
            "confidence_score": round(final_confidence, 2),
            "summary": f"Verification completed for {metadata['name']}. Project shows {method_results['additionality_status'].lower()} additionality with {geo_results['findings'].lower()}",
            "flags": all_flags,
            "satellite_findings": {
                "ndvi_change": geo_results['ndvi_change'],
                "fire_events_detected": fire_data['fire_count'],
                "land_use_consistency": geo_results['land_use_consistency'],
                "raw_ndvi": satellite_data['ndvi_mean']
            },
            "methodology_results": {
                "additionality_check": method_results['additionality_status'],
                "monitoring_check": method_results['monitoring_check']
            },
            "evidence": [
                f"Registry: {registry}",
                f"Methodology: {metadata['methodology']}",
                f"Satellite Source: {satellite_data['source']}",
                f"Fire Source: {fire_data['source']}"
            ]
        }
        
        # 7. Index into Gaia Knowledge Base
        try:
            self.knowledge_agent.add_report_to_knowledge_base(report)
        except Exception as e:
            print(f"[ERROR] Gaia Indexing Failed: {e}")
            
        return report
