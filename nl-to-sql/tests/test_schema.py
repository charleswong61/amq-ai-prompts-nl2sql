"""Tests for CEA database schema constants."""

from src.schema import CEA_SCHEMA, COMMON_PATTERNS


class TestCEASchema:
    """Test CEA database schema constants."""
    
    def test_schema_structure(self):
        """Test schema has expected structure."""
        assert "tables" in CEA_SCHEMA
        assert "relationships" in CEA_SCHEMA
        assert "business_keys" in CEA_SCHEMA
    
    def test_required_tables(self):
        """Test all required tables are present."""
        tables = CEA_SCHEMA["tables"]
        assert "cea_db.agent_dim" in tables
        assert "cea_db.customer_dim" in tables
        assert "cea_db.event_fact" in tables
    
    def test_table_structure(self):
        """Test table structure is correct."""
        agent_table = CEA_SCHEMA["tables"]["cea_db.agent_dim"]
        assert "description" in agent_table
        assert "columns" in agent_table
        assert "primary_key" in agent_table
        assert "business_key" in agent_table
        
        # Check key columns exist
        columns = agent_table["columns"]
        assert "agent_sk" in columns
        assert "staffno" in columns
        assert "is_current" in columns
    
    def test_business_keys(self):
        """Test business key mappings."""
        business_keys = CEA_SCHEMA["business_keys"]
        assert business_keys["customer"] == "nino"
        assert business_keys["claimant"] == "nino"
        assert business_keys["staff"] == "staffno"
        assert business_keys["agent"] == "staffno"
        assert business_keys["event"] == "source_event_id"
    
    def test_relationships(self):
        """Test relationship definitions."""
        relationships = CEA_SCHEMA["relationships"]
        assert "agent_event" in relationships
        assert "customer_event" in relationships
        
        agent_event = relationships["agent_event"]
        assert "description" in agent_event
        assert "join" in agent_event
    
    def test_common_patterns(self):
        """Test common query patterns are defined."""
        assert "customer_count" in COMMON_PATTERNS
        assert "agent_performance" in COMMON_PATTERNS
        assert "event_trends" in COMMON_PATTERNS
        
        # Verify patterns contain SQL
        assert "SELECT" in COMMON_PATTERNS["customer_count"]
        assert "cea_db.customer_dim" in COMMON_PATTERNS["customer_count"]
