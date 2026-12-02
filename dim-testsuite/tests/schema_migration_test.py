import unittest
from dim.models import SCHEMA_VERSION, OutputUpdate
from dim.models.migrate import gather_graph


class SchemaMigrationTest(unittest.TestCase):
    def test_schema_version_is_14(self):
        self.assertEqual(SCHEMA_VERSION, "14")

    def test_outputupdate_has_composite_index(self):
        indexes = {idx.name: [col.name for col in idx.columns] for idx in OutputUpdate.__table__.indexes}
        self.assertIn('ix_output_id_transaction', indexes)
        self.assertEqual(indexes['ix_output_id_transaction'], ['output_id', 'transaction'])

    def test_migration_and_rollback_scripts_in_graph(self):
        graph = gather_graph()
        self.assertIn(('14', 'migrate_13_to_14.sql'), graph.get('13', []))
        self.assertIn(('13', 'rollback_14_to_13.sql'), graph.get('14', []))
