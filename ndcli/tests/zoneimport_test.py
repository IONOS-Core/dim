"""Unit tests for dimcli.zoneimport.

These tests use a fake server object and need no DIM middleware.
"""

import logging
import textwrap

from dimcli import zoneimport


class FakeServer(object):
    """Records the rr_create calls of import_zone."""

    def __init__(self):
        self.rr_create_calls = []

    def zone_list(self, pattern=None):
        return []

    def zone_create(self, zone_name, **kwargs):
        return {'messages': []}

    def rr_create(self, **kwargs):
        self.rr_create_calls.append(kwargs)
        return {'messages': []}

    def calls_for(self, name, rr_type):
        return [c for c in self.rr_create_calls
                if c['name'] == name and c['type'] == rr_type]


ZONE = textwrap.dedent('''\
    example.com.            3600 IN SOA ns.example.com. dnsadmin.example.com. 1 28800 7200 604800 3600
    example.com.            3600 IN NS  ns.example.net.
    www.example.com.        3600 IN A    192.0.2.10
    www.example.com.        3600 IN AAAA 2001:db8::10
    *.client.example.com.   3600 IN A    192.0.2.5
    *.client.example.com.   3600 IN AAAA 2001:db8::5
    *.example.com.          3600 IN A    192.0.2.6
    *.mail.example.com.     3600 IN MX   10 mx.example.net.
    *.txt.example.com.      3600 IN TXT  "v=spf1 -all"
    ''')


def _import(caplog):
    server = FakeServer()
    with caplog.at_level(logging.DEBUG):
        zoneimport.import_zone(server, ZONE, zone_name='example.com')
    return server


def test_wildcard_a_and_aaaa_are_created_without_ptr(caplog):
    server = _import(caplog)
    for name, rr_type in (('*.client.example.com.', 'A'),
                          ('*.client.example.com.', 'AAAA'),
                          ('*.example.com.', 'A')):
        calls = server.calls_for(name, rr_type)
        assert len(calls) == 1, (name, rr_type)
        assert calls[0]['create_linked'] is False, (name, rr_type)


def test_wildcard_a_and_aaaa_log_a_warning_and_no_error(caplog):
    _import(caplog)
    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    errors = [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR]
    assert errors == []
    for src in ('*.client.example.com. 3600 IN A 192.0.2.5',
                '*.client.example.com. 3600 IN AAAA 2001:db8::5',
                '*.example.com. 3600 IN A 192.0.2.6'):
        assert any(src in w for w in warnings), src


def test_plain_a_and_aaaa_keep_ptr_creation(caplog):
    server = _import(caplog)
    for rr_type in ('A', 'AAAA'):
        calls = server.calls_for('www.example.com.', rr_type)
        assert len(calls) == 1, rr_type
        assert 'create_linked' not in calls[0], rr_type


def test_other_wildcard_types_are_unchanged(caplog):
    server = _import(caplog)
    for name, rr_type in (('*.mail.example.com.', 'MX'),
                          ('*.txt.example.com.', 'TXT')):
        calls = server.calls_for(name, rr_type)
        assert len(calls) == 1, (name, rr_type)
        assert 'create_linked' not in calls[0], (name, rr_type)
