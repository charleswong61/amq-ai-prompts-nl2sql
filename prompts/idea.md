I want to build a web user interface for users to ask natural language questions against a relational database with the following database schema (in DDL) and get a sparkSQL query that will answer that question:
[Database schema]
             CREATE TABLE cea_db.agent_dim (
                agent_sk	string,
                uc_agent_id	string,
                staffno	string,
                uc_team_id	string,
                uc_team_name	string,
                uc_team_type	string,
                uc_site_id	string,
                uc_is_team_leader	boolean,
                uc_start_date	date,
                uc_site_name	string,
                uc_site_area	string,
                uc_site_type	string,
                uc_service_centre_name	string,
                source_of_change	string,
                from_date	timestamp,
                to_date	timestamp,
                is_current	boolean,
                created_ts	timestamp,
                created_by	string,
                updated_ts	timestamp,
                )
            CREATE TABLE cea_db.customer_dim (
                customer_sk	string,
                nino	string,
                nino_short	string,
                uc_active_contract_fk	string,
                uc_site_id	string,
                uc_site_name	string,
                source_of_change	string,
                from_date	timestamp,
                to_date	timestamp,
                is_current	boolean,
                created_ts	timestamp,
                created_by	string,
                updated_ts	timestamp,
                updated_by	string,
                )
            CREATE TABLE cea_db.event_fact (
                event_sk	string,
                source_event_id	string,
                event_initiated_ts	timestamp,
                event_start_ts	timestamp,
                event_end_ts	timestamp,
                event_initiated_date_fk	int,
                event_initiated_time_fk	string,
                event_start_date_fk	int,
                event_start_time_fk	string,
                event_end_date_fk	int,
                event_end_time_fk	string,
                interaction_type_fk	string,
                completed_by_agent_fk	string,
                contract_fk	string,
                customer_fk	string,
                source_customer_id	string,
                event_type_fk	string,
                event_status_fk	string,
                created_ts	timestamp,
                created_by	string,
                )

              Please note the following unique identifiers for various objects:
              - customer or claimant: nino
              - staff or agent: staffno
              - event: source_event_id
