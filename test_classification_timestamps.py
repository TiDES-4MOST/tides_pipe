"""Check that reruns refresh classification timestamps in SQL writes."""

import unittest
from unittest.mock import MagicMock

from tides_pipe.modules.classifiers import m25_combiner, tom_combiner
from tides_pipe.modules.classifiers.ngsf_handler import NgsfHandler
from tides_pipe.modules.classifiers.snid_handler import SnidHandler


class ClassificationTimestampTests(unittest.TestCase):
    def setUp(self):
        self.conn = MagicMock()
        self.cursor = self.conn.cursor.return_value.__enter__.return_value
        self.cursor.rowcount = 1
        self.cursor.fetchone.return_value = None

    def test_spectrum_and_legacy_classifier_updates_refresh_timestamp(self):
        for handler_class in (NgsfHandler, SnidHandler):
            for specid in (1234, None):
                with self.subTest(handler=handler_class.__name__, specid=specid):
                    self.cursor.reset_mock()
                    handler = handler_class(config={})
                    handler._db_connect = lambda: self.conn
                    args = ('42', specid, '20260702', {'sn_type': 'Ibc'})
                    if handler_class is SnidHandler:
                        handler._save_result_unified(*args, api_resp=None)
                    else:
                        handler._save_result_unified(*args)
                    statements = [call.args[0] for call in self.cursor.execute.call_args_list]
                    self.assertTrue(any('created = NOW()' in sql for sql in statements))

    def test_both_combiner_upserts_refresh_timestamp_on_conflict(self):
        for combiner in (m25_combiner, tom_combiner):
            for specid in (1234, None):
                with self.subTest(combiner=combiner.__name__, specid=specid):
                    self.cursor.reset_mock()
                    combiner.store_global(self.conn, 42, specid, {'sn_type': 'Ibc'})
                    statements = [call.args[0] for call in self.cursor.execute.call_args_list]
                    upsert = next(sql for sql in statements if 'INSERT INTO pipeline_classification_global' in sql)
                    self.assertIn('ON CONFLICT', upsert)
                    self.assertRegex(upsert, r'created\s*=\s*NOW\(\)')