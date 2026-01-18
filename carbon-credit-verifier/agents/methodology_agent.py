class MethodologyAgent:
    """Agent for rule-based methodology validation (Additionality, Baselines)."""
    
    def validate(self, metadata):
        """Runs checks based on project methodology and registry attributes."""
        methodology = metadata.get('methodology', '').lower()
        monitoring_freq = metadata.get('monitoring_frequency', '').lower()
        
        flags = []
        score_impact = 0

        # Rule 1: Monitoring Frequency
        if 'standard' in monitoring_freq or '2 years' in monitoring_freq:
            flags.append({
                "severity": "Medium",
                "description": "Monitoring frequency is low (>= 2 years). Satellite data may reveal unrecorded loss.",
                "source": "Methodology Check"
            })
            score_impact += 15
            
        # Rule 2: Methodology Vetting
        is_safe_methodology = any(m in methodology for m in ['redd+', 'vm0007', 'ar-acm'])
        if not is_safe_methodology:
             flags.append({
                "severity": "Low",
                "description": "Legacy methodology detected. Baseline plausibility may be lower than current standards.",
                "source": "Methodology Check"
            })
             score_impact += 10

        # Rule 3: Vintage check
        vintage = int(metadata.get('vintage', 2020))
        if vintage < 2015:
            flags.append({
                "severity": "High",
                "description": "Old vintage detected. Project may no longer meet modern additionality requirements.",
                "source": "Methodology Check"
            })
            score_impact += 25

        confidence_score = max(0, 100 - score_impact)
        
        return {
            "confidence_score": confidence_score,
            "flags": flags,
            "additionality_status": "Plausible" if confidence_score > 60 else "Questionable",
            "monitoring_check": "Standard" if "annual" in monitoring_freq else "Below Standard"
        }
