import requests
from bs4 import BeautifulSoup
import json

class RegistryAgent:
    """Agent for scraping and retrieving metadata from public carbon registries."""
    
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def fetch_project_metadata(self, project_id, registry="Verra"):
        """Fetches metadata for a given project ID from the specified registry."""
        if registry == "Verra":
            return self._scrape_verra(project_id)
        elif registry == "Gold Standard":
            return self._fetch_gold_standard(project_id)
        else:
            return {"error": f"Registry '{registry}' not supported."}

    def _scrape_verra(self, project_id):
        """Mocks or scrapes Verra public project page."""
        # Realistic Verra mock as scraping can be brittle for a local demo
        # In a production version, we would use their public search API or beautifulsoup
        mock_data = {
            "VCS123": {
                "name": "Amazonas REDD+ Preservation Project",
                "location": {"latitude": -3.4653, "longitude": -62.2159, "country": "Brazil"},
                "methodology": "VM0007 REDD+ Methodology",
                "vintage": "2020",
                "total_credits": 1500000,
                "status": "Registered",
                "monitoring_frequency": "Annual"
            },
            "VCS456": {
                "name": "Reforestation in Indonesia",
                "location": {"latitude": -0.7893, "longitude": 113.9213, "country": "Indonesia"},
                "methodology": "AR-ACM0003",
                "vintage": "2022",
                "total_credits": 500000,
                "status": "Registered",
                "monitoring_frequency": "Monthly"
            }
        }
        
        result = mock_data.get(project_id)
        if result:
            return result
        
        # Fallback for unknown IDs as a basic template
        return {
            "project_id": project_id,
            "name": f"Generic Forest Project {project_id}",
            "location": {"latitude": 0.0, "longitude": 0.0, "country": "Unknown"},
            "methodology": "Standard Baseline",
            "vintage": "2023",
            "total_credits": 100000,
            "status": "Active",
            "monitoring_frequency": "Every 2 years"
        }

    def _fetch_gold_standard(self, project_id):
        """Mocks or fetches from Gold Standard's public registry."""
        mock_gs_data = {
            "GS789": {
                "name": "Improved Cookstoves in Kenya",
                "location": {"latitude": -1.2921, "longitude": 36.8219, "country": "Kenya"},
                "methodology": "TPDDL Kitchen Methodology",
                "vintage": "2021",
                "total_credits": 250000,
                "status": "Verified",
                "monitoring_frequency": "Annual"
            }
        }
        return mock_gs_data.get(project_id, {"error": "Project not found in Gold Standard mock database."})
