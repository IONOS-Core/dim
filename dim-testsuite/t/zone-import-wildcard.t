# A wildcard A or AAAA record cannot get a PTR record. "ndcli import zone"
# imports it like "ndcli create rr ... --only-forward" and logs a warning.
$ ndcli create container 74.209.0.0/16
INFO - Creating container 74.209.0.0/16 in layer3domain default
$ ndcli create pool test-wild
$ ndcli modify pool test-wild add subnet 74.209.12.64/27
INFO - Created subnet 74.209.12.64/27 in layer3domain default
WARNING - Creating zone 12.209.74.in-addr.arpa without profile
WARNING - Primary NS for this Domain is now localhost.
$ ndcli create container 2001:db8::/32
INFO - Creating container 2001:db8::/32 in layer3domain default
$ ndcli create pool test-wild6
$ ndcli modify pool test-wild6 add subnet 2001:db8:12::/64
INFO - Created subnet 2001:db8:12::/64 in layer3domain default
WARNING - Creating zone 0.0.0.0.2.1.0.0.8.b.d.0.1.0.0.2.ip6.arpa without profile
WARNING - Primary NS for this Domain is now localhost.

$ cat <<EOF | ndcli import zone wild.test
wild.test.          3600 IN SOA ns.wild.test. dnsadmin.wild.test. 2026120301 28800 7200 604800 3600
prod.wild.test.     3600 IN A    74.209.12.67
prod.wild.test.     3600 IN AAAA 2001:db8:12::67
*.prod.wild.test.   3600 IN A    74.209.12.68
*.prod.wild.test.   3600 IN AAAA 2001:db8:12::68
EOF
INFO - Creating zone wild.test
RECORD - wild.test. 3600 IN SOA ns.wild.test. dnsadmin.wild.test. 2026120301 28800 7200 604800 3600
INFO - Creating RR @ SOA ns.wild.test. dnsadmin.wild.test. 2026120301 28800 7200 604800 3600 in zone wild.test
RECORD - prod.wild.test. 3600 IN A 74.209.12.67
INFO - Marked IP 74.209.12.67 from layer3domain default as static
INFO - Creating RR prod A 74.209.12.67 in zone wild.test
INFO - Creating RR 67 PTR prod.wild.test. in zone 12.209.74.in-addr.arpa
RECORD - prod.wild.test. 3600 IN AAAA 2001:db8:12::67
INFO - Marked IP 2001:db8:12::67 from layer3domain default as static
INFO - Creating RR prod AAAA 2001:db8:12::67 in zone wild.test
INFO - Creating RR 7.6.0.0.0.0.0.0.0.0.0.0.0.0.0.0 PTR prod.wild.test. in zone 0.0.0.0.2.1.0.0.8.b.d.0.1.0.0.2.ip6.arpa
RECORD - *.prod.wild.test. 3600 IN A 74.209.12.68
WARNING - Not creating PTR for wildcard record *.prod.wild.test. 3600 IN A 74.209.12.68
INFO - Marked IP 74.209.12.68 from layer3domain default as static
INFO - Creating RR *.prod A 74.209.12.68 in zone wild.test
RECORD - *.prod.wild.test. 3600 IN AAAA 2001:db8:12::68
WARNING - Not creating PTR for wildcard record *.prod.wild.test. 3600 IN AAAA 2001:db8:12::68
INFO - Marked IP 2001:db8:12::68 from layer3domain default as static
INFO - Creating RR *.prod AAAA 2001:db8:12::68 in zone wild.test

# the wildcard records exist and have no PTR record
$ ndcli delete rr *.prod.wild.test. a 74.209.12.68
INFO - Deleting RR *.prod A 74.209.12.68 from zone wild.test
INFO - Freeing IP 74.209.12.68 from layer3domain default
$ ndcli delete rr *.prod.wild.test. aaaa 2001:db8:12::68
INFO - Deleting RR *.prod AAAA 2001:db8:12::68 from zone wild.test
INFO - Freeing IP 2001:db8:12::68 from layer3domain default
$ ndcli delete rr prod.wild.test. a 74.209.12.67
INFO - Deleting RR prod A 74.209.12.67 from zone wild.test
INFO - Deleting RR 67 PTR prod.wild.test. from zone 12.209.74.in-addr.arpa
INFO - Freeing IP 74.209.12.67 from layer3domain default
$ ndcli delete rr prod.wild.test. aaaa 2001:db8:12::67
INFO - Deleting RR prod AAAA 2001:db8:12::67 from zone wild.test
INFO - Deleting RR 7.6.0.0.0.0.0.0.0.0.0.0.0.0.0.0 PTR prod.wild.test. from zone 0.0.0.0.2.1.0.0.8.b.d.0.1.0.0.2.ip6.arpa
INFO - Freeing IP 2001:db8:12::67 from layer3domain default

$ ndcli delete zone wild.test
$ ndcli modify pool test-wild remove subnet 74.209.12.64/27
INFO - Deleting zone 12.209.74.in-addr.arpa
$ ndcli delete pool test-wild
$ ndcli delete container 74.209.0.0/16
INFO - Deleting container 74.209.0.0/16 from layer3domain default
$ ndcli modify pool test-wild6 remove subnet 2001:db8:12::/64
INFO - Deleting zone 0.0.0.0.2.1.0.0.8.b.d.0.1.0.0.2.ip6.arpa
$ ndcli delete pool test-wild6
$ ndcli delete container 2001:db8::/32
INFO - Deleting container 2001:db8::/32 from layer3domain default
