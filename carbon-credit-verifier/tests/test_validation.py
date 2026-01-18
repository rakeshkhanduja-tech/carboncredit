import pytest
from pipelines.verify_credit import VerificationPipeline

def test_pipeline_basic():
    """Test the basic pipeline flow for a known mock ID."""
    pipeline = VerificationPipeline()
    result = pipeline.run("VCS123", "Verra")
    
    assert "project_id" in result
    assert result["project_id"] == "VCS123"
    assert result["confidence_score"] > 0
    assert "satellite_findings" in result
    assert "flags" in result

def test_invalid_registry():
    """Test handling of unsupported registries."""
    pipeline = VerificationPipeline()
    result = pipeline.run("VCS123", "Unknown Registry")
    
    assert "error" in result
    assert "not supported" in result["error"]

def test_confidence_calculation():
    """Validate that the confidence score is within logical bounds."""
    pipeline = VerificationPipeline()
    result = pipeline.run("VCS456", "Verra")
    
    score = result["confidence_score"]
    assert 0 <= score <= 100
