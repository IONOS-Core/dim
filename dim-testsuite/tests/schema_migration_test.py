import unittest
from dim.models import SCHEMA_VERSION, OutputUpdate, Ipblock
from dim.models.migrate import gather_graph


class SchemaMigrationTest(unittest.TestCase):
    def test_schema_version_is_15(self):
        self.assertEqual(SCHEMA_VERSION, "15")

    def test_outputupdate_has_composite_index(self):
        indexes = {idx.name: [col.name for col in idx.columns] for idx in OutputUpdate.__table__.indexes}
        self.assertIn('ix_output_id_transaction', indexes)
        self.assertEqual(indexes['ix_output_id_transaction'], ['output_id', 'transaction'])

    def test_ipblock_unique_key_has_version(self):
        keys = [[col.name for col in c.columns] for c in Ipblock.__table_constraints__]
        self.assertIn(['address', 'prefix', 'layer3domain_id', 'version'], keys)

    def test_migration_and_rollback_scripts_in_graph(self):
        graph = gather_graph()
        self.assertIn(('14', 'migrate_13_to_14.sql'), graph.get('13', []))
        self.assertIn(('13', 'rollback_14_to_13.sql'), graph.get('14', []))
        self.assertIn(('15', 'migrate_14_to_15.sql'), graph.get('14', []))
        self.assertIn(('14', 'rollback_15_to_14.sql'), graph.get('15', []))
