"""Unit tests for "ndcli modify zone set attrs" without a DIM server.

The server returns messages (for example a warning about a short
dnssec_validity_skew) and ndcli must print them. Servers older than this
change return nothing, and ndcli must accept that.
"""

import logging
from unittest import TestCase

from dimcli import CLI
from dimcli.cliparse import Namespace


WARNING = 'Setting dnssec_validity_skew to less than 3600 seconds (1 hour) is not recommended (see RFC 6781)'


class FakeServer(object):
    def __init__(self, result):
        self.result = result
        self.calls = []

    def zone_set_attrs(self, zone, attributes, **options):
        self.calls.append((zone, attributes, options))
        return self.result


class Capture(logging.Handler):
    def __init__(self):
        logging.Handler.__init__(self, level=logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append((record.levelno, record.getMessage()))


def set_attrs_logged(result, attributes):
    logger = logging.getLogger('ndcli')
    capture = Capture()
    old_level = logger.level
    logger.addHandler(capture)
    logger.setLevel(logging.DEBUG)
    try:
        server = set_attrs(result, attributes)
    finally:
        logger.removeHandler(capture)
        logger.setLevel(old_level)
    return server, capture.records


def set_attrs(result, attributes):
    cli = CLI()
    cli._client = FakeServer(result)
    args = Namespace(zonename='a.com', attributes=attributes, fields=None)
    cli._set_zone_attrs(args, profile=False)
    return cli._client


class SetZoneAttrsTest(TestCase):
    def test_server_warning_is_printed(self):
        server, logged = set_attrs_logged({'messages': [(30, WARNING)]}, ['dnssec_validity_skew:1800'])
        self.assertEqual(logged, [(logging.WARNING, WARNING)])
        self.assertEqual(server.calls, [('a.com', {'dnssec_validity_skew': '1800'}, {})])

    def test_no_messages_prints_nothing(self):
        server, logged = set_attrs_logged({'messages': []}, ['dnssec_validity_skew:7200'])
        self.assertEqual(logged, [])

    def test_old_server_without_result(self):
        server, logged = set_attrs_logged(None, ['dnssec_validity_skew:7200'])
        self.assertEqual(logged, [])
        self.assertEqual(len(server.calls), 1)
