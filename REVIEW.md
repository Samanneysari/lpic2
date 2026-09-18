# Teaching-depth review and validation record

Review date: 2026-09-18. Target: [LPIC-2 objectives version 4.5, exams 201-450 and 202-450](https://www.lpi.org/our-certifications/exam-201-202-objectives/).

## Assessment of the starting material

The repository already had all 41 primary objective sections, a modular two-exam structure, glossary, distribution notes, 82 general recall questions with answers, a lab catalogue, and a much deeper DNS/web path. It was useful study material, but not uniformly a complete teach-yourself course for a first-time Linux reader.

The main gaps were prerequisites assumed rather than taught, command-family boilerplate masquerading as exact line explanations, service examples not connected into a workflow, weak negative/verification tests, and unsafe or inconsistent details. A successful structural checker counted rows and objective mentions; it could not detect a table describing an obsolete command or a syllabus heading absent from the actual chapter.

## Improvements in this revision

| Area | Improvement |
|---|---|
| First-time reader | A Linux foundations bridge with thirteen worked command sequences, permissions/streams/packages/processes/networking/restore explanations, safe VM setup, and exercises with answers |
| Every objective | A learning workbook covering all 41 objectives with purpose, three explained situations, and a diagnostic check/answer for each |
| Connected workflows | Guided OpenLDAP setup/parents/modification/ACL tests, isolated PAM control experiments, Samba AD member identity flow, Postfix map activation, Dovecot 2.3 LMTP/Sieve delivery, OpenVPN PKI/routing/revocation, and confined FTP scenarios |
| Line explanations | Command-specific explanations for many previously generic systemctl, ip, make, tar, kernel, Apache/Nginx, TLS, and Dovecot rows; corrected physical-line ordering and escaping |
| Boot/recovery | Correct initramfs PID-1 handoff; filesystem repair requires an unmounted target rather than a generic read-only-mount exception |
| Network/security | TLS verification retained in the curl example; IPv4/IPv6 route distinction; safer firewall-rule order and privileged save/restore redirections |
| File access | Consistent NFS export/client namespace; removal of blanket WordPress permission normalization that exposed credentials or widened upload access |
| Identity/services | DHCP restart instead of unsupported reload assumption; ISC DHCP maintenance warning; LDAP new-password prompt and correct DN meaning; no shadow-hash output in routine practice |
| Mail/VPN | Size rejection precedes Sieve stop; explicit Dovecot 2.3/2.4 boundary; missing OpenVPN DH/client credential settings supplied; keepalive semantics corrected |
| Automated checks | Coverage comes from actual primary headings, tables must match exact nonempty code lines/order, all 41 workbook sections need three cases, regression tests, and non-executing shell syntax checks |

## What verification does and does not establish

Run python3 scripts/check_docs.py, python3 -m unittest discover -s scripts -p 'test_*.py', and python3 scripts/check_shell_examples.py from the repository root.

These checks verify local links, fences, whitespace, known unsafe-text patterns, actual objective headings, workbook structure, exact code/table correspondence, checker regressions, and Bash syntax. They do **not** prove technical completeness, pedagogical quality, or runtime service correctness. Those require review and an actual lab.

No full multi-distribution/multi-VM service certification was performed in this revision. AD membership, DHCP broadcasts/relay, LDAP TLS/SSSD, SMTP relay restrictions, delivery/quota/submission policy, FTP access, kernel boot, real storage recovery, and VPN routing/revocation must be tested in a properly configured isolated environment. Native service validators and remote allowed/denied-path checks remain essential. Do not interpret a syntax check as a claim that a server was deployed successfully.

## Honest scope

This is an expanded LPIC-2 self-study guide with an entry-level bridge, not a claim that every beginner Linux/LPIC-1 topic or every production Linux scenario is now covered exhaustively. LPIC-2 builds on LPIC-1; use the linked prerequisite course for its full syllabus. Service installation details and supported behavior depend on distribution, package version, and lab design. Historic exam tools must not automatically become new production choices.

The preserved legacy notes are historical source material, **not executable instructions**. They contain obsolete, unsafe, or malformed examples excluded from the active teaching/checks; use only the corrected modular path. No certification or job-readiness guarantee follows from reading the repository. Completion means you can perform, explain, diagnose, and recover the objective workflows independently.

Keep improving the course using concrete evidence: a confusing paragraph, a missing prerequisite, a failed validator with exact versions, or a reproducible lab result. The goal is reliable understanding, not a larger heading count.
