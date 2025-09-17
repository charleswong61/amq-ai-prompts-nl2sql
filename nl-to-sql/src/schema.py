"""CEA database schema definitions and constants."""

from typing import Dict, Any

# CEA Database Schema
CEA_SCHEMA: Dict[str, Any] = {
    "tables": {
        "cea_db.agent_dim": {
            "description": "Agent/staff dimension table",
            "columns": {
                "agent_sk": {"type": "string", "description": "Agent surrogate key"},
                "uc_agent_id": {"type": "string", "description": "UC agent identifier"},
                "staffno": {"type": "string", "description": "Staff number (business key)"},
                "uc_team_id": {"type": "string", "description": "UC team identifier"},
                "uc_team_name": {"type": "string", "description": "UC team name"},
                "uc_team_type": {"type": "string", "description": "UC team type"},
                "uc_site_id": {"type": "string", "description": "UC site identifier"},
                "uc_is_team_leader": {"type": "boolean", "description": "Is team leader flag"},
                "uc_start_date": {"type": "date", "description": "UC start date"},
                "uc_site_name": {"type": "string", "description": "UC site name"},
                "uc_site_area": {"type": "string", "description": "UC site area"},
                "uc_site_type": {"type": "string", "description": "UC site type"},
                "uc_service_centre_name": {"type": "string", "description": "UC service centre name"},
                "source_of_change": {"type": "string", "description": "Source of change"},
                "from_date": {"type": "timestamp", "description": "Valid from date"},
                "to_date": {"type": "timestamp", "description": "Valid to date"},
                "is_current": {"type": "boolean", "description": "Current record flag"},
                "created_ts": {"type": "timestamp", "description": "Created timestamp"},
                "created_by": {"type": "string", "description": "Created by user"},
                "updated_ts": {"type": "timestamp", "description": "Updated timestamp"}
            },
            "primary_key": "agent_sk",
            "business_key": "staffno"
        },
        "cea_db.customer_dim": {
            "description": "Customer dimension table",
            "columns": {
                "customer_sk": {"type": "string", "description": "Customer surrogate key"},
                "nino": {"type": "string", "description": "National Insurance Number (business key)"},
                "nino_short": {"type": "string", "description": "Short NINO"},
                "uc_active_contract_fk": {"type": "string", "description": "UC active contract foreign key"},
                "uc_site_id": {"type": "string", "description": "UC site identifier"},
                "uc_site_name": {"type": "string", "description": "UC site name"},
                "source_of_change": {"type": "string", "description": "Source of change"},
                "from_date": {"type": "timestamp", "description": "Valid from date"},
                "to_date": {"type": "timestamp", "description": "Valid to date"},
                "is_current": {"type": "boolean", "description": "Current record flag"},
                "created_ts": {"type": "timestamp", "description": "Created timestamp"},
                "created_by": {"type": "string", "description": "Created by user"},
                "updated_ts": {"type": "timestamp", "description": "Updated timestamp"},
                "updated_by": {"type": "string", "description": "Updated by user"}
            },
            "primary_key": "customer_sk",
            "business_key": "nino"
        },
        "cea_db.event_fact": {
            "description": "Event fact table",
            "columns": {
                "event_sk": {"type": "string", "description": "Event surrogate key"},
                "source_event_id": {"type": "string", "description": "Source event identifier (business key)"},
                "event_initiated_ts": {"type": "timestamp", "description": "Event initiated timestamp"},
                "event_start_ts": {"type": "timestamp", "description": "Event start timestamp"},
                "event_end_ts": {"type": "timestamp", "description": "Event end timestamp"},
                "event_initiated_date_fk": {"type": "int", "description": "Event initiated date foreign key"},
                "event_initiated_time_fk": {"type": "string", "description": "Event initiated time foreign key"},
                "event_start_date_fk": {"type": "int", "description": "Event start date foreign key"},
                "event_start_time_fk": {"type": "string", "description": "Event start time foreign key"},
                "event_end_date_fk": {"type": "int", "description": "Event end date foreign key"},
                "event_end_time_fk": {"type": "string", "description": "Event end time foreign key"},
                "interaction_type_fk": {"type": "string", "description": "Interaction type foreign key"},
                "completed_by_agent_fk": {"type": "string", "description": "Completed by agent foreign key"},
                "contract_fk": {"type": "string", "description": "Contract foreign key"},
                "customer_fk": {"type": "string", "description": "Customer foreign key"},
                "source_customer_id": {"type": "string", "description": "Source customer identifier"},
                "event_type_fk": {"type": "string", "description": "Event type foreign key"},
                "event_status_fk": {"type": "string", "description": "Event status foreign key"},
                "created_ts": {"type": "timestamp", "description": "Created timestamp"},
                "created_by": {"type": "string", "description": "Created by user"}
            },
            "primary_key": "event_sk",
            "business_key": "source_event_id"
        }
    },
    "relationships": {
        "agent_event": {
            "description": "Agent to Event relationship",
            "join": "cea_db.agent_dim.agent_sk = cea_db.event_fact.completed_by_agent_fk"
        },
        "customer_event": {
            "description": "Customer to Event relationship", 
            "join": "cea_db.customer_dim.customer_sk = cea_db.event_fact.customer_fk"
        }
    },
    "business_keys": {
        "customer": "nino",
        "claimant": "nino", 
        "staff": "staffno",
        "agent": "staffno",
        "event": "source_event_id"
    }
}

# Common query patterns for few-shot examples
COMMON_PATTERNS = {
    "customer_count": "SELECT COUNT(DISTINCT nino) FROM cea_db.customer_dim WHERE is_current = true",
    "agent_performance": """
        SELECT a.staffno, a.uc_team_name, COUNT(e.event_sk) as event_count 
        FROM cea_db.agent_dim a 
        JOIN cea_db.event_fact e ON a.agent_sk = e.completed_by_agent_fk 
        WHERE a.is_current = true 
        GROUP BY a.staffno, a.uc_team_name 
        ORDER BY event_count DESC
    """,
    "event_trends": """
        SELECT DATE(event_initiated_ts) as event_date, COUNT(*) as event_count
        FROM cea_db.event_fact 
        GROUP BY DATE(event_initiated_ts) 
        ORDER BY event_date DESC
    """
}
