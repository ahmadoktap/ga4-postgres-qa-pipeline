import unittest
import pandas as pd
import sqlite3
from io import StringIO  # For in-memory CSV; replace with pd.read_csv('sample_ga4_data.csv') for file

# Sample GA4-like data (simulate export; in prod, load from real GA4 BigQuery/CSV)
SAMPLE_GA4_DATA = """event_date,event_name,event_params_key,event_params_value
2023-01-01,page_view,ga_session_id,12345
2023-01-01,page_view,ga_session_id,67890
2023-01-02,click,button_id,submit
2023-01-02,click,button_id,cancel
"""

class TestGAToPostgresPipeline(unittest.TestCase):
    def setUp(self):
        # Step 1: Simulate GA4 Data Ingestion (Load)
        self.original_df = pd.read_csv(StringIO(SAMPLE_GA4_DATA))
        
        # Step 2: Basic ETL Transformation (e.g., clean dates, filter invalid)
        self.etl_df = self.original_df.copy()
        self.etl_df['event_date'] = pd.to_datetime(self.etl_df['event_date'])  # Ensure type integrity
        self.etl_df = self.etl_df.dropna()  # Remove nulls if any (your integrity check)
        
        # Step 3: Mock PostgreSQL with SQLite (in-memory DB for testing)
        # In prod: Use sqlalchemy: from sqlalchemy import create_engine; engine = create_engine('postgresql://user:pass@host/db')
        self.conn = sqlite3.connect(':memory:')
        self.cursor = self.conn.cursor()
        
        # Create Schema (from requirements docs review)
        self.cursor.execute("""
            CREATE TABLE ga4_events (
                event_date DATE,
                event_name VARCHAR(50),
                event_params_key VARCHAR(50),
                event_params_value VARCHAR(50)
            )
        """)
        
        # Step 4: Insert ETL Data (simulate pipeline sync)
        self.etl_df.to_sql('ga4_events', self.conn, if_exists='append', index=False)
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_row_count_completeness(self):
        """Test: Verify all rows from GA4 are inserted (completeness - no data loss in ETL)."""
        expected_count = len(self.original_df)
        actual_count = pd.read_sql_query("SELECT COUNT(*) FROM ga4_events", self.conn).iloc[0, 0]
        self.assertEqual(actual_count, expected_count, "Row count mismatch - data loss detected during sync")

    def test_data_integrity_sample_values(self):
        """Test: Validate specific values for integrity (e.g., session IDs accurate post-ETL)."""
        # Simulate sample query from your role (e.g., for Looker Studio dashboard)
        query_result = pd.read_sql_query("SELECT * FROM ga4_events WHERE event_date = '2023-01-01'", self.conn)
        self.assertEqual(len(query_result), 2, "Incorrect number of page_view events - sync inaccuracy")
        self.assertIn('12345', query_result['event_params_value'].values, "Session ID missing/inaccurate - integrity fail")

    def test_schema_validation(self):
        """Test: Ensure column types and nulls match schema (from requirements review)."""
        # Check schema columns/types
        schema_query = pd.read_sql_query("PRAGMA table_info(ga4_events)", self.conn)
        expected_columns = ['event_date', 'event_name', 'event_params_key', 'event_params_value']
        self.assertListEqual(list(schema_query['name']), expected_columns, "Schema columns mismatch - requirements discrepancy")
        
        # Check for unexpected nulls (your integrity validation)
        null_check = pd.read_sql_query("SELECT COUNT(*) FROM ga4_events WHERE event_params_value IS NULL", self.conn).iloc[0, 0]
        self.assertEqual(null_check, 0, "Unexpected null values - data integrity issue")

    # Bonus: Extend for Looker Studio Integration
    def test_looker_dashboard_readiness(self):
        """Test: Export query results match expected dashboard metrics (e.g., monthly reporting automation)."""
        # Simulate dashboard query: Aggregate sessions for reporting
        agg_query = pd.read_sql_query("SELECT COUNT(DISTINCT event_params_value) as unique_sessions FROM ga4_events WHERE event_name = 'page_view'", self.conn)
        expected_sessions = 2  # From sample
        self.assertEqual(agg_query['unique_sessions'].iloc[0], expected_sessions, "Dashboard metric mismatch - reporting automation fail")

if __name__ == '__main__':
    # Run all tests
    unittest.main(verbosity=2)