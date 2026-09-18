# LPIC-2 Complete Study Guide

This repository is a beginner-friendly study guide for the Linux Professional Institute LPIC-2 certification.

It follows LPIC-2 objectives version 4.5:

- Exam 201-450
- Exam 202-450

The official objectives are available at [Linux Professional Institute](https://www.lpi.org/our-certifications/exam-201-202-objectives/).

> This guide explains the exam subjects in simple English. It does not contain real exam questions and it does not replace hands-on practice.

## Beginner-first teaching promise

Each exam chapter first explains what the subject is, how it works, and why an administrator uses it. Procedures come afterward. Every non-empty command and configuration line shown in the active topic chapters is followed by a line-by-line explanation table. The full learning contract and scope are in [lpic2.md](lpic2.md).

## How to use this guide

1. Start with the [Linux foundations bridge](docs/foundations.md), then the [objective learning workbook](docs/objective-workbook.md).
2. Read the topics in order. Type commands only after checking their prerequisites and safety notes in a disposable virtual machine; do not execute alternative or destructive examples blindly.
3. Complete the labs after each topic.
4. Review the glossary when a term is unclear.
5. Take the practice test.
6. Read the answer key only after completing the test.

Never run storage, firewall, bootloader, or deletion commands on a production server while learning.

## Example environment

Examples use the domain **realsam.ir** and its subdomains:

| Service | Example name |
|---|---|
| Authoritative DNS | ns1.realsam.ir, ns2.realsam.ir |
| Web service | www.realsam.ir |
| Mail service | mail.realsam.ir |
| File service | files.realsam.ir |
| Directory service | ldap.realsam.ir |
| Proxy service | proxy.realsam.ir |
| VPN service | vpn.realsam.ir |
| Back-end web nodes | backend1.realsam.ir, backend2.realsam.ir |

Private labs use addresses such as 10.20.0.0/24. Public examples use the documentation ranges 192.0.2.0/24, 198.51.100.0/24, and 203.0.113.0/24.

These are isolated lab examples, not permission to contact public hosts. Resolve `realsam.ir` names through your own lab DNS or an explicit client override. Documentation addresses are not usable public server addresses. Never start a DHCP server on a bridged home, school, or workplace network.

LPIC-2 is an advanced administration qualification, not a replacement for LPIC-1. The foundations bridge introduces the skills used here; for the full entry-level syllabus, study [LPIC-1](https://github.com/Samanneysari/lpic1_document) too. See the [review and validation record](REVIEW.md) for the distinction between objective coverage, teaching depth, and runtime verification.

## Exam 201-450

| Objectives | Topic | Guide |
|---|---|---|
| 200.1-200.2 | Capacity Planning | [Topic 200](docs/exam-201/topic-200-capacity-planning.md) |
| 201.1-201.3 | Linux Kernel | [Topic 201](docs/exam-201/topic-201-linux-kernel.md) |
| 202.1-202.3 | System Startup | [Topic 202](docs/exam-201/topic-202-system-startup.md) |
| 203.1-203.3 | Filesystems and Devices | [Topic 203](docs/exam-201/topic-203-filesystems.md) |
| 204.1-204.3 | Advanced Storage | [Topic 204](docs/exam-201/topic-204-storage.md) |
| 205.1-205.3 | Network Configuration | [Topic 205](docs/exam-201/topic-205-networking.md) |
| 206.1-206.3 | System Maintenance | [Topic 206](docs/exam-201/topic-206-maintenance.md) |

## Exam 202-450

| Objectives | Topic | Guide |
|---|---|---|
| 207.1-207.3 | DNS hierarchy, end-to-end resolution, records, BIND, rDNS/PTR, and DNS security | [Topic 207](docs/exam-202/topic-207-dns.md) |
| 208.1-208.4 | HTTP, Apache, HTTPS/TLS, Squid, Nginx, web serving, and reverse proxying | [Topic 208](docs/exam-202/topic-208-http-services.md) · [Deep web-server path](docs/exam-202/topic-208/README.md) |
| 209.1-209.2 | File Sharing | [Topic 209](docs/exam-202/topic-209-file-sharing.md) |
| 210.1-210.4 | Network Client Management | [Topic 210](docs/exam-202/topic-210-client-management.md) |
| 211.1-211.3 | Email Services | [Topic 211](docs/exam-202/topic-211-email.md) |
| 212.1-212.5 | System Security | [Topic 212](docs/exam-202/topic-212-security.md) |

## Complete objective checklist

The [objective coverage checklist](OBJECTIVES.md) maps all 41 objectives and their official weights to this guide.

## Practice material

- [Hands-on labs](labs/README.md)
- [Three explained situations per objective](docs/objective-workbook.md)
- [Connected LDAP, PAM, Samba AD, mail, VPN, and FTP labs](docs/guided-services.md)
- [Practice questions](practice/questions.md)
- [Answer key](practice/answers.md)
- [Distribution differences](docs/distribution-notes.md)
- [Glossary](GLOSSARY.md)
- [Official references](REFERENCES.md)
- [Topic 208 deep web-server labs, exercises, and production checklists](docs/exam-202/topic-208/README.md)
- [Optional LAMP, LEMP, and WordPress appendix](appendices/web-stacks.md)

## Safe command pattern

For every service:

1. Back up the configuration.
2. Make one controlled change.
3. Test syntax.
4. Reload when possible.
5. Check status and logs.
6. Test from a client.
7. Roll back when validation fails.

~~~bash
sudo named-checkconf -z
sudo apachectl configtest
sudo nginx -t
sudo squid -k parse
sudo dhcpd -t -cf /etc/dhcp/dhcpd.conf
~~~

**Line-by-line explanation**

| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo named-checkconf -z</code> | Uses administrator access to parse BIND configuration and load every primary zone in validation mode without reloading the running service. |
| 2 | <code>sudo apachectl configtest</code> | Uses administrator access to parse the complete Apache configuration and report syntax errors. |
| 3 | <code>sudo nginx -t</code> | Uses administrator access to parse Nginx configuration and verify referenced files can be opened. |
| 4 | <code>sudo squid -k parse</code> | Uses administrator access to parse Squid configuration without starting or reloading the proxy. |
| 5 | <code>sudo dhcpd -t -cf /etc/dhcp/dhcpd.conf</code> | Uses administrator access to test the selected DHCP configuration file without starting the DHCP server. |

## Repository history

The original notes are preserved unchanged at [legacy/lpic2-original.md](legacy/lpic2-original.md). The root [lpic2.md](lpic2.md) is the detailed entrance and learning contract for the corrected modular guide.
