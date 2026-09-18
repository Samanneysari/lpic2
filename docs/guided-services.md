# Guided service labs: fill the gaps between isolated commands

<!-- BEGIN BEGINNER FOUNDATION -->
These labs connect the examples in Topics 209–212. Read the corresponding topic first. Work only on fresh disposable VMs; snapshots, console access, private lab DNS, and a second administrative session are prerequisites. Copying a fragment is not the same as deploying a service. Record versions and confirm every assumed path, account, unit, and module exists.

The mail lab deliberately targets Dovecot 2.3, as packaged in Debian 12. Newer Dovecot 2.4 configuration is different: use its migration guide rather than pasting these settings. OpenVPN examples target 2.5/2.6 with Easy-RSA 3. LDAP examples target OpenLDAP 2.5/2.6 using cn=config and MDB. Distribution defaults remain part of the setup.
<!-- END BEGINNER FOUNDATION -->

## 1. OpenLDAP: setup, discover, modify, and prove ACL behavior (210.3–210.4)

An LDAP server stores entries in a tree. First configure a fresh Debian-family lab with slapd and ldap-utils from its supported packages. During package configuration, choose DNS domain realsam.ir, organization Realsam Lab, a unique administrator password, and the MDB database. If using dpkg-reconfigure slapd, do so only on a disposable new instance: its choices can replace an existing database. Confirm the suffix is dc=realsam,dc=ir and that the base entry exists. Load the supplied inetOrgPerson schema if it is not already loaded; posixAccount also needs the NIS schema.

Keep the data interface confined to loopback until verified TLS is configured. The local ldapi socket is a Unix-domain connection; SASL EXTERNAL can authenticate the local OS identity according to the package's ACLs without putting a password on the command line. Do not assume the OS root identity is automatically the remote directory administrator.

### Example 1: discover the actual database DN

~~~bash
sudo ldapsearch -Q -Y EXTERNAL -H ldapi:/// -LLL -b cn=config '(olcDatabase=*)' dn olcSuffix
sudo ldapsearch -Q -Y EXTERNAL -H ldapi:/// -LLL -b cn=schema,cn=config '(objectClass=olcSchemaConfig)' cn
ldapsearch -x -H ldap://127.0.0.1 -LLL -b dc=realsam,dc=ir -s base '(objectClass=*)' dn
~~~

<!-- LINE-BY-LINE SERVICES-01 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo ldapsearch -Q -Y EXTERNAL -H ldapi:/// -LLL -b cn=config '(olcDatabase=*)' dn olcSuffix</code> | Uses local root's authorized SASL EXTERNAL identity (-Y) over the Unix socket (-H), quietly (-Q), and prints concise LDIF (-LLL). Searches configuration for database entries and requests their DN/suffix; copy the DN whose suffix is dc=realsam,dc=ir. |
| 2 | <code>sudo ldapsearch -Q -Y EXTERNAL -H ldapi:/// -LLL -b cn=schema,cn=config '(objectClass=olcSchemaConfig)' cn</code> | Lists loaded schema names. Verify inetorgperson and, for Unix-account examples, nis before adding entries that use their object classes. |
| 3 | <code>ldapsearch -x -H ldap://127.0.0.1 -LLL -b dc=realsam,dc=ir -s base '(objectClass=*)' dn</code> | Performs a read-only anonymous simple-bind search against loopback, limited to the base entry. No password is transmitted. Access may be denied after the ACL exercise; that is different from a missing server. |

Expected result: discover your actual MDB configuration DN; commonly it is olcDatabase={1}mdb,cn=config, but do not guess. If EXTERNAL is denied, inspect the vendor's local configuration authentication policy rather than disabling ACLs.

### Example 2: add the missing parent entry

Save the following text as people.ldif in your private lab directory. LDIF blank lines separate entries; dn is the entry identifier, not a normal attribute value.

~~~ldif
dn: ou=People,dc=realsam,dc=ir
objectClass: organizationalUnit
ou: People
~~~

<!-- LINE-BY-LINE SERVICES-02 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>dn: ou=People,dc=realsam,dc=ir</code> | Names an organizational-unit entry directly below the existing suffix. |
| 2 | <code>objectClass: organizationalUnit</code> | Selects a schema class for organizational units; it requires the ou attribute. |
| 3 | <code>ou: People</code> | Supplies that required organizational-unit name and matches the entry's naming component. |

~~~bash
ldapadd -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -f people.ldif
ldapadd -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -f alice.ldif
ldappasswd -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -S 'uid=alice,ou=People,dc=realsam,dc=ir'
~~~

<!-- LINE-BY-LINE SERVICES-03 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>ldapadd -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -f people.ldif</code> | Adds the parent using the data administrator and a prompted password over the local socket. Stop if the entry already exists; do not treat ldapadd as an update command. |
| 2 | <code>ldapadd -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -f alice.ldif</code> | Adds the Alice entry from Topic 210, after its parent and required schemas exist. Choose an unused UID/GID for Unix identity integration. |
| 3 | <code>ldappasswd -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -S 'uid=alice,ou=People,dc=realsam,dc=ir'</code> | Prompts for the administrator's bind password (-W) and Alice's new password (-S), then performs a password-modify operation. Do not put either secret into LDIF or history. |

### Example 3: update one attribute, then verify it

Save change.ldif:

~~~ldif
dn: uid=alice,ou=People,dc=realsam,dc=ir
changetype: modify
replace: mail
mail: alice@realsam.ir
~~~

<!-- LINE-BY-LINE SERVICES-04 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>dn: uid=alice,ou=People,dc=realsam,dc=ir</code> | Selects Alice's existing entry; its parent is not being modified. |
| 2 | <code>changetype: modify</code> | Declares a modification operation rather than a new entry. |
| 3 | <code>replace: mail</code> | Replaces all existing mail values with the values supplied next. |
| 4 | <code>mail: alice@realsam.ir</code> | Supplies the new contact-address value. It does not create an email mailbox. |

~~~bash
ldapmodify -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -f change.ldif
ldapsearch -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -LLL -b ou=People,dc=realsam,dc=ir '(uid=alice)' mail
~~~

<!-- LINE-BY-LINE SERVICES-05 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>ldapmodify -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -f change.ldif</code> | Authenticates locally and applies the reviewed LDIF operation. |
| 2 | <code>ldapsearch -x -H ldapi:/// -D 'cn=admin,dc=realsam,dc=ir' -W -LLL -b ou=People,dc=realsam,dc=ir '(uid=alice)' mail</code> | Searches the People subtree for Alice and prints mail, proving the intended value rather than trusting a command's lack of error output. |

### Example 4: explicit ordered ACLs

For later Unix/SSSD integration, Alice needs more than inetOrgPerson. With the supplied NIS schema loaded, apply this additional LDIF as the data administrator using ldapmodify. Verify the numeric IDs are unused in all local/domain mappings first; these numbers are illustrative. Save it separately from the ACL file:

~~~ldif
dn: uid=alice,ou=People,dc=realsam,dc=ir
changetype: modify
add: objectClass
objectClass: posixAccount
-
add: uidNumber
uidNumber: 10001
-
add: gidNumber
gidNumber: 10001
-
add: homeDirectory
homeDirectory: /home/alice
-
add: loginShell
loginShell: /bin/bash
~~~

<!-- LINE-BY-LINE SERVICES-POSIX -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>dn: uid=alice,ou=People,dc=realsam,dc=ir</code> | Targets Alice's existing entry; this does not create a second Alice. |
| 2 | <code>changetype: modify</code> | Selects modifications to existing data. |
| 3 | <code>add: objectClass</code> | Adds another object-class value while preserving inetOrgPerson. |
| 4 | <code>objectClass: posixAccount</code> | Adds the auxiliary Unix-account schema class, requiring numeric IDs and a home path. |
| 5 | <code>-</code> | Separates modification operations within this LDIF record. |
| 6 | <code>add: uidNumber</code> | Starts addition of the numeric Unix user identifier. |
| 7 | <code>uidNumber: 10001</code> | Supplies the illustrative UID after checking for collisions. |
| 8 | <code>-</code> | Ends the UID addition before the next operation. |
| 9 | <code>add: gidNumber</code> | Starts addition of the primary Unix group identifier. |
| 10 | <code>gidNumber: 10001</code> | Supplies the illustrative GID; also provision a matching group entry or supported group source. |
| 11 | <code>-</code> | Separates the group-ID operation. |
| 12 | <code>add: homeDirectory</code> | Starts addition of a home-directory attribute. |
| 13 | <code>homeDirectory: /home/alice</code> | Records the intended home path; LDAP does not create that directory on clients. |
| 14 | <code>-</code> | Separates the home-path operation. |
| 15 | <code>add: loginShell</code> | Starts addition of the login-shell attribute. |
| 16 | <code>loginShell: /bin/bash</code> | Records a shell that must exist and be allowed by each client's policy. |

Create a corresponding posixGroup entry with cn and gidNumber 10001, and memberUid: alice if supplementary membership is intended. A primary GID match does not require memberUid, but the group must still resolve. Provision a correctly owned home on each login client or use its supported home-creation PAM policy. Before configuring SSSD, provision verified LDAPS/StartTLS, client CA trust, protected root-only sssd.conf, NSS/PAM integration through vendor tooling, and explicit access rules. With the anonymous-denying ACL below, configure a restricted lookup bind; a generic anonymous SSSD lookup will fail. Verify getent passwd alice, getent group, id alice, then a fresh permitted login and a denied-account test separately. Do not equate a directory contact record with a functioning Unix login.

Back up the existing cn=config and data with protected slapcat output and a VM snapshot before replacing ACLs. Use your discovered MDB DN in the first line below; {1} is illustrative. Never apply this to the config database or an existing production directory. Save acl.ldif:

~~~ldif
dn: olcDatabase={1}mdb,cn=config
changetype: modify
replace: olcAccess
olcAccess: {0}to attrs=userPassword by self =xw by anonymous auth by * none
olcAccess: {1}to * by users read by * none
~~~

<!-- LINE-BY-LINE SERVICES-06 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>dn: olcDatabase={1}mdb,cn=config</code> | Targets the actual data database's configuration entry; substitute the discovery result. |
| 2 | <code>changetype: modify</code> | Requests a change to existing configuration. |
| 3 | <code>replace: olcAccess</code> | Replaces every existing access-rule value on this entry. This deliberately discards old rules, so preserve and review them first. |
| 4 | <code>olcAccess: {0}to attrs=userPassword by self =xw by anonymous auth by * none</code> | First rule protects password values: self gets authentication/write privileges without read, anonymous gets only authentication checks, everyone else gets none. This permits binds without publishing hashes. |
| 5 | <code>olcAccess: {1}to * by users read by * none</code> | Second rule permits authenticated users to read other data and denies anonymous access. This is a small lab policy, not per-department authorization. |

~~~bash
sudo ldapmodify -Q -Y EXTERNAL -H ldapi:/// -f acl.ldif
ldapsearch -x -H ldapi:/// -LLL -b dc=realsam,dc=ir '(uid=alice)' mail
ldapsearch -x -H ldapi:/// -D 'uid=alice,ou=People,dc=realsam,dc=ir' -W -LLL -b dc=realsam,dc=ir '(uid=alice)' mail userPassword
~~~

<!-- LINE-BY-LINE SERVICES-07 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo ldapmodify -Q -Y EXTERNAL -H ldapi:/// -f acl.ldif</code> | Applies the config change using the package-authorized local administrative identity. Configuration changes are live; no blanket restart is required. |
| 2 | <code>ldapsearch -x -H ldapi:/// -LLL -b dc=realsam,dc=ir '(uid=alice)' mail</code> | Tests anonymous visibility. Expect no readable Alice data under this policy; servers may hide the base as noSuchObject rather than return a simple permission error. |
| 3 | <code>ldapsearch -x -H ldapi:/// -D 'uid=alice,ou=People,dc=realsam,dc=ir' -W -LLL -b dc=realsam,dc=ir '(uid=alice)' mail userPassword</code> | Tests as Alice, not rootdn: expect mail but no readable password value. A successful bind proves auth privilege is distinct from read privilege. |

Rollback: restore the saved olcAccess values through the authorized local config connection or restore the VM snapshot. Remote integration additionally needs provisioned TLS cert/key/CA, hostname checks, client trust, and appropriate least-privileged directory lookup credentials. This lab's anonymous-read-denying ACL means SSSD cannot anonymously enumerate accounts: configure its authorized lookup bind securely rather than weakening the policy accidentally. Read the [OpenLDAP configuration guide](https://www.openldap.org/doc/admin26/slapdconf2.html) and [ACL guide](https://www.openldap.org/doc/admin26/access-control.html).

## 2. PAM: demonstrate stack controls without breaking SSH (210.2)

Use a disposable Debian-family VM with pamtester installed from its repository and an existing normal account labuser with a known dummy lab password. Keep the root console open. Create only /etc/pam.d/lpic2-demo, not common-auth, login, sudo, or sshd. pamtester is a small test application invoking a named PAM service.

### Example 1: a successful local stack

~~~pam
auth required pam_unix.so
account required pam_unix.so
session required pam_limits.so
~~~

<!-- LINE-BY-LINE SERVICES-08 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>auth required pam_unix.so</code> | Validates a local password; failure is remembered even if later required steps succeed. |
| 2 | <code>account required pam_unix.so</code> | Checks local account policy such as expiration; successful authentication alone is not account authorization. |
| 3 | <code>session required pam_limits.so</code> | Applies configured resource limits when a session is opened; this does not test the password. |

~~~bash
sudo pamtester lpic2-demo labuser authenticate acct_mgmt
sudo pamtester lpic2-demo labuser open_session close_session
~~~

<!-- LINE-BY-LINE SERVICES-09 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo pamtester lpic2-demo labuser authenticate acct_mgmt</code> | Tests this isolated service's authentication and account groups, prompting for labuser's password. Try correct and incorrect dummy passwords. |
| 2 | <code>sudo pamtester lpic2-demo labuser open_session close_session</code> | Invokes session setup/cleanup. It is a module-flow demonstration, not a complete interactive login or proof that authentication ran in this separate invocation. |

### Example 2: why a later success cannot erase required failure

Replace only the demo service's auth group with:

~~~pam
auth required pam_deny.so
auth sufficient pam_permit.so
auth required pam_unix.so
~~~

<!-- LINE-BY-LINE SERVICES-10 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>auth required pam_deny.so</code> | Deliberately records an authentication failure; required continues the stack. |
| 2 | <code>auth sufficient pam_permit.so</code> | Deliberately succeeds, but cannot return overall success because a previous required module failed. This is an experiment, never a real login policy. |
| 3 | <code>auth required pam_unix.so</code> | Still tests the local credential; even a correct password cannot remove the earlier failure. |

Repeat the authenticate test: expect rejection. Change the first control to requisite and repeat: its failure terminates the auth stack before the password module. Restore the original demo and prove success again. Never copy pam_permit into a real authentication stack. See the [Linux-PAM project](https://github.com/linux-pam/linux-pam) and installed pam.conf(5)/pam_unix(8) manuals.

## 3. Samba AD membership: the missing identity workflow (209.1)

Use a separate fresh member VM, not the standalone share VM. This requires an already functioning isolated AD domain with DNS/Kerberos, a delegated join account, and synchronized clocks. The following assumes realm REALSAM.IR, NetBIOS domain REALSAM, and a Samba package with winbind/idmap_rid. Do not deploy a new domain controller just by changing security=ads; member and controller roles are different.

Place these settings in the existing smb.conf global section, after backing it up:

~~~ini
[global]
    security = ads
    workgroup = REALSAM
    realm = REALSAM.IR
    idmap config * : backend = tdb
    idmap config * : range = 3000-7999
    idmap config REALSAM : backend = rid
    idmap config REALSAM : range = 10000-999999
    winbind use default domain = no
~~~

<!-- LINE-BY-LINE SERVICES-11 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>[global]</code> | Begins server-wide Samba settings. Merge into the existing section, not a conflicting second configuration. |
| 2 | <code>security = ads</code> | Selects AD member authentication, which requires a join and working Kerberos/DNS. |
| 3 | <code>workgroup = REALSAM</code> | Sets the AD domain's actual short NetBIOS name. |
| 4 | <code>realm = REALSAM.IR</code> | Sets its Kerberos realm. Confirm the realm rather than deriving it blindly from a hostname. |
| 5 | <code>idmap config * : backend = tdb</code> | Uses local allocated mappings for identities not handled by the explicit domain backend. |
| 6 | <code>idmap config * : range = 3000-7999</code> | Reserves a range for those mappings; check it does not collide with local users or any other range. |
| 7 | <code>idmap config REALSAM : backend = rid</code> | Derives this domain's Unix IDs from AD relative IDs using the rid backend. This is an alternative to centrally supplied Unix attributes with idmap_ad. |
| 8 | <code>idmap config REALSAM : range = 10000-999999</code> | Defines a separate domain mapping range. Keep it consistent across member hosts and never change an established mapping casually. |
| 9 | <code>winbind use default domain = no</code> | Keeps domain qualification explicit, avoiding ambiguous local versus domain usernames. |

~~~bash
testparm -s
dig _ldap._tcp.dc._msdcs.realsam.ir SRV
timedatectl status
sudo net ads join -U 'REALSAM\joinuser'
sudo systemctl restart winbind
net ads testjoin
wbinfo -t
wbinfo -i 'REALSAM\alice'
~~~

<!-- LINE-BY-LINE SERVICES-12 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>testparm -s</code> | Parses Samba configuration without pausing for confirmation; resolve errors before joining. |
| 2 | <code>dig _ldap._tcp.dc._msdcs.realsam.ir SRV</code> | Checks domain-controller service discovery through your AD DNS. Stop if it queries an unintended public namespace. |
| 3 | <code>timedatectl status</code> | Inspects clock/time-sync status; verify synchronization with the intended source because Kerberos rejects excessive skew. |
| 4 | <code>sudo net ads join -U 'REALSAM\joinuser'</code> | Creates/updates machine membership using a prompted delegated credential. This mutates your lab AD; use only the intended isolated domain. |
| 5 | <code>sudo systemctl restart winbind</code> | Starts a fresh winbind process with the member settings. Unit names vary by package. |
| 6 | <code>net ads testjoin</code> | Checks this machine's AD join using stored membership credentials; a successful join does not prove domain-user lookup works. |
| 7 | <code>wbinfo -t</code> | Checks the machine trust secret through winbind. Membership success alone does not prove user identity resolution. |
| 8 | <code>wbinfo -i 'REALSAM\alice'</code> | Looks up the domain user's mapped Unix account information. Verify the resulting UID/GID are in the chosen range. |

To expose domain identities to ordinary Unix applications, use the distribution's supported winbind NSS/PAM integration and verify getent/id. Do not mix SSSD and winbind identity ownership without a supported design. Then create a share limited to a known domain group and test allowed/denied clients, Unix permissions, and logs. Rollback includes the saved config and an intentional machine leave/domain-object cleanup under your AD lab policy. [Samba member-server documentation](https://wiki.samba.org/index.php/Setting_up_Samba_as_a_Domain_Member) explains package-specific integration.

## 4. Postfix map and Dovecot delivery integration (211.1–211.3)

Use a private Debian 12 VM with Postfix, Dovecot 2.3, dovecot-lmtpd, and dovecot-sieve installed, existing local users Alice/Bob, working homes, and provisioned verified TLS as in Topic 211. Keep SMTP limited to loopback/the intended lab clients and mynetworks narrowly scoped. Do not send Internet mail from this exercise. Preserve the existing package auth/userdb configuration.

### Example 1: activate and query the virtual alias map

Topic 211's support/sales mappings can rewrite addresses in an already local domain; they do not require making that same domain a virtual mailbox domain. Save the map at /etc/postfix/virtual, then:

~~~bash
sudo postmap /etc/postfix/virtual
sudo postconf -e 'virtual_alias_maps = hash:/etc/postfix/virtual'
postmap -q support@realsam.ir hash:/etc/postfix/virtual
sudo postfix check
sudo systemctl reload postfix
~~~

<!-- LINE-BY-LINE SERVICES-13 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo postmap /etc/postfix/virtual</code> | Builds the default indexed map database from the text file. This assumes hash support; inspect postconf -m if the package uses a different map backend. |
| 2 | <code>sudo postconf -e 'virtual_alias_maps = hash:/etc/postfix/virtual'</code> | Writes the setting into main.cf, connecting the map to actual address rewriting. It replaces this setting's prior value; back it up first. |
| 3 | <code>postmap -q support@realsam.ir hash:/etc/postfix/virtual</code> | Queries the compiled map. Expect alice, proving the key/value lookup before testing delivery. |
| 4 | <code>sudo postfix check</code> | Checks configuration/path/ownership conditions reported by Postfix; it is not a full remote relay-policy test. |
| 5 | <code>sudo systemctl reload postfix</code> | Applies the reviewed Postfix config without a full restart. Continue only after the previous checks passed. |

An actual virtual-alias-only domain is a separate domain class: list that alternate domain in virtual_alias_domains, add its address mappings, and keep it out of mydestination and virtual_mailbox_domains. Reject unknown recipients rather than adding a broad catch-all. Test an unauthorized third-party relay attempt through a lab-only external vantage point; it must be denied.

### Example 2: deliver local-user mail through LMTP and Sieve

Merge these Dovecot 2.3 settings into the appropriate package files. Preserve existing plugins and do not duplicate an existing listener/protocol block:

~~~dovecot
protocols = imap lmtp
service lmtp {
    unix_listener /var/spool/postfix/private/dovecot-lmtp {
        user = postfix
        group = postfix
        mode = 0600
    }
}
protocol lmtp {
    postmaster_address = postmaster@realsam.ir
    mail_plugins = $mail_plugins sieve
}
plugin {
    sieve = file:~/sieve;active=~/.dovecot.sieve
}
~~~

<!-- LINE-BY-LINE SERVICES-14 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>protocols = imap lmtp</code> | Enables mailbox access and LMTP delivery. Add pop3 only if the lab needs it and the package is installed. |
| 2 | <code>service lmtp {</code> | Opens the LMTP service configuration. |
| 3 | <code>unix_listener /var/spool/postfix/private/dovecot-lmtp {</code> | Creates a local delivery socket inside the Postfix spool so the selected Postfix processes can reach it. |
| 4 | <code>user = postfix</code> | Makes Postfix the socket owner. |
| 5 | <code>group = postfix</code> | Assigns its group; ensure the package account exists. |
| 6 | <code>mode = 0600</code> | Limits socket access to its owner; the Postfix delivery process uses that identity. |
| 7 | <code>}</code> | Closes the listener definition. |
| 8 | <code>}</code> | Closes the LMTP service block. |
| 9 | <code>protocol lmtp {</code> | Opens settings specifically for LMTP deliveries. |
| 10 | <code>postmaster_address = postmaster@realsam.ir</code> | Provides the postmaster sender/contact identity for delivery behavior. Ensure the local alias is deliverable. |
| 11 | <code>mail_plugins = $mail_plugins sieve</code> | Preserves inherited mail plugins and adds Sieve for this delivery protocol. The installed plugin must exist. |
| 12 | <code>}</code> | Closes protocol settings. |
| 13 | <code>plugin {</code> | Opens the Dovecot 2.3 plugin settings block. |
| 14 | <code>sieve = file:~/sieve;active=~/.dovecot.sieve</code> | Stores scripts below the user's home/sieve directory and identifies the active script through ~/.dovecot.sieve. This is version-specific, not 2.4 syntax. |
| 15 | <code>}</code> | Closes plugin settings. |

~~~bash
sudo doveconf -n
sudo systemctl restart dovecot
sudo postconf -e 'mailbox_transport = lmtp:unix:private/dovecot-lmtp'
sudo postfix check
sudo systemctl reload postfix
sudo ss -xlpn
~~~

<!-- LINE-BY-LINE SERVICES-15 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo doveconf -n</code> | Parses and prints nondefault effective Dovecot settings; review listener, plugins, userdb, home, and mailbox location. Protect output containing internal settings. |
| 2 | <code>sudo systemctl restart dovecot</code> | Activates the newly enabled protocol/listener in this disposable lab; existing mail sessions disconnect. Restart is used here because enabled protocols changed. |
| 3 | <code>sudo postconf -e 'mailbox_transport = lmtp:unix:private/dovecot-lmtp'</code> | Routes local-user mailbox delivery through the LMTP socket, relative to Postfix's queue directory. For virtual mailboxes the corresponding setting is virtual_transport, not this local-user setting. |
| 4 | <code>sudo postfix check</code> | Checks the modified Postfix setup before applying it. |
| 5 | <code>sudo systemctl reload postfix</code> | Applies the transport choice after validation. |
| 6 | <code>sudo ss -xlpn</code> | Lists listening Unix sockets with processes; locate dovecot-lmtp rather than assuming a TCP port must be present. |

### Example 3: activate a filter and prove the delivery path

As Alice, create ~/sieve, save Topic 211's corrected filter as ~/sieve/filter.sieve, and ensure these files belong to Alice. In Alice's login shell:

~~~bash
sievec "$HOME/sieve/filter.sieve"
ln -s "$HOME/sieve/filter.sieve" "$HOME/.dovecot.sieve"
~~~

<!-- LINE-BY-LINE SERVICES-16 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sievec "$HOME/sieve/filter.sieve"</code> | Compiles the script and reports unsupported extensions/syntax errors. Successful compilation does not by itself activate it. |
| 2 | <code>ln -s "$HOME/sieve/filter.sieve" "$HOME/.dovecot.sieve"</code> | Creates the configured active-script link. If an active path already exists, inspect/back it up rather than force-overwriting it. |

As the administrator, create Alice's Projects mailbox with doveadm if needed and submit only a harmless local message:

~~~bash
sudo doveadm mailbox create -u alice Projects
printf 'To: alice@realsam.ir\nSubject: [Project] lab\n\nHarmless lab message.\n' | /usr/sbin/sendmail alice@realsam.ir
sudo doveadm search -u alice mailbox Projects HEADER Subject '[Project]'
sudo journalctl -u postfix -u dovecot --since '-5 minutes' --no-pager
~~~

<!-- LINE-BY-LINE SERVICES-17 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo doveadm mailbox create -u alice Projects</code> | Creates the destination mailbox for Alice; skip creation if it already exists. Some Sieve fileinto setups require a preexisting mailbox unless :create support is used. |
| 2 | <code>printf 'To: alice@realsam.ir\nSubject: [Project] lab\n\nHarmless lab message.\n' &#124; /usr/sbin/sendmail alice@realsam.ir</code> | Formats headers, a blank header/body separator, and dummy body, then submits to Postfix's compatibility interface. This is local submission, not proof of authenticated network submission. |
| 3 | <code>sudo doveadm search -u alice mailbox Projects HEADER Subject '[Project]'</code> | Searches Alice's Projects folder for the marked message; a result confirms filtering/delivery beyond mere queue acceptance. |
| 4 | <code>sudo journalctl -u postfix -u dovecot --since '-5 minutes' --no-pager</code> | Reads recent service journal records. Some mail packages log worker events mainly through syslog; also inspect /var/log/mail.log or the installed logger's destination. |

Test an unmarked message (normal INBOX delivery) and a synthetic oversized message (size rule first) separately. If delivery bypasses Sieve, inspect transport, socket, userdb, active link, plugin loading, and logs. Roll back saved transport/plugin settings and restart/reload the affected service after native validation. [Dovecot's LMTP integration guide](https://doc.dovecot.org/2.3/configuration_manual/howto/postfix_dovecot_lmtp/) documents the distinction between mailbox_transport and virtual_transport.

## 5. OpenVPN: create identities, deploy files, route, and revoke (212.5)

Provision OpenVPN 2.5/2.6 and Easy-RSA 3 from official distribution packages. On a Debian-family lab, make-cadir is supplied by the easy-rsa package. Use a dedicated nonshared PKI directory; the CA private key is a high-value secret. This example generates test endpoint keys on the lab CA machine for convenience; stronger deployments generate endpoint private keys on each endpoint and transfer only CSRs/certificates.

### Example 1: create a protected test PKI

~~~bash
umask 077
make-cadir "$HOME/lpic2-vpn-pki"
cd "$HOME/lpic2-vpn-pki"
./easyrsa init-pki
./easyrsa build-ca
./easyrsa build-server-full vpn.realsam.ir nopass
./easyrsa build-client-full client1
./easyrsa gen-crl
openvpn --genkey secret ta.key
~~~

<!-- LINE-BY-LINE SERVICES-18 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>umask 077</code> | Makes newly created files/directories inaccessible to group/others by default in this shell. |
| 2 | <code>make-cadir "$HOME/lpic2-vpn-pki"</code> | Creates a new Easy-RSA working directory on Debian-family packaging. Do not reuse an existing valuable CA directory; other distributions provide a different copy/setup workflow. |
| 3 | <code>cd "$HOME/lpic2-vpn-pki"</code> | Selects that private directory for subsequent relative paths. |
| 4 | <code>./easyrsa init-pki</code> | Initializes the new PKI tree. Reinitializing an established PKI is destructive and requires a different recovery plan. |
| 5 | <code>./easyrsa build-ca</code> | Creates a CA key/certificate, prompting for a protecting passphrase and CA identity. Keep the passphrase and encrypted CA key out of Git. |
| 6 | <code>./easyrsa build-server-full vpn.realsam.ir nopass</code> | Generates/signs a server-role certificate with this name. nopass leaves the server key unencrypted for unattended lab startup, so filesystem access must be tightly restricted. The CA still uses its own passphrase. |
| 7 | <code>./easyrsa build-client-full client1</code> | Generates/signs a unique client identity with a passphrase-protected private key. Do not reuse it across clients. |
| 8 | <code>./easyrsa gen-crl</code> | Creates a signed revocation list; its validity period must be monitored and renewed even when no certificates have just been revoked. |
| 9 | <code>openvpn --genkey secret ta.key</code> | Generates the shared tls-crypt control-channel key. It is a secret, not a CA or endpoint certificate. |

Deploy pki/ca.crt, pki/issued/vpn.realsam.ir.crt, pki/private/vpn.realsam.ir.key, pki/crl.pem, and ta.key to the server's chosen configuration directory. Deploy ca.crt, pki/issued/client1.crt, pki/private/client1.key, and ta.key to client1 through a protected authenticated channel. Do not deploy pki/private/ca.key to either endpoint. Private endpoint/tls-crypt keys should be root-only on a service host. The public CRL must remain readable after OpenVPN drops privilege; restrictive parent-directory permissions can block it even if its own mode is readable.

Use Topic 212's corrected TLS configs, with absolute paths to these files or an explicit working directory. On Debian server layout, /etc/openvpn/server/server.conf normally pairs with openvpn-server@server; package layouts elsewhere differ. Verify the chosen unit and account/group before starting. dh none selects ECDH, not an absence of protected key exchange. For 2.5/2.6 explicitly compatible data-ciphers such as AES-256-GCM:AES-128-GCM can be set on both sides after checking support; do not resurrect obsolete ciphers/compression just to silence an error.

### Example 2: prove tunnel and routing separately

After provisioning and reviewing the server config, start only the isolated lab service with console access:

~~~bash
sudo systemctl start openvpn-server@server
sudo journalctl -u openvpn-server@server --since '-5 minutes' --no-pager
sudo openvpn --config ./client.conf
~~~

<!-- LINE-BY-LINE SERVICES-19 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>sudo systemctl start openvpn-server@server</code> | Starts the instance associated with server.conf in the installed Debian-family layout. Stop if your unit points elsewhere; inspect systemctl cat first. |
| 2 | <code>sudo journalctl -u openvpn-server@server --since '-5 minutes' --no-pager</code> | Checks bounded server logs for key access, CRL, interface, cipher, and initialization errors. There is no universal OpenVPN option here that proves the full config without starting it. |
| 3 | <code>sudo openvpn --config ./client.conf</code> | Run on the client VM in a separate terminal. Starts the client in the foreground, prompts for its protected key, and permits observation of server identity/handshake. Ctrl+C stops this test connection. |

For the default subnet server example, the server tunnel address is commonly 10.30.0.1. On the client, inspect ip address and route, then test that tunnel endpoint. To reach server LAN 10.20.0.0/24, deliberately push `route 10.20.0.0 255.255.255.0`, enable server forwarding, permit only the intended forwarded flows, and provide a LAN return route for 10.30.0.0/24 via the VPN server. NAT is an alternative with different attribution, not an automatic requirement. Do not push a default route for a split-tunnel lab.

For a site-to-site client behind which LAN 10.40.0.0/24 exists, server-side route 10.40.0.0 255.255.255.0 sends kernel traffic to the tunnel; a client-specific iroute for that LAN selects the correct OpenVPN peer. A client-config-dir entry must match that client's certificate name. Add counterpart routes, forwarding and filters on both sites. A kernel route alone does not tell a multi-client OpenVPN server which peer owns a remote LAN.

### Example 3: revoke one identity without destroying the CA

On the protected CA machine, in the same PKI directory:

~~~bash
./easyrsa revoke client1
./easyrsa gen-crl
openssl crl -in pki/crl.pem -noout -lastupdate -nextupdate
~~~

<!-- LINE-BY-LINE SERVICES-20 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>./easyrsa revoke client1</code> | Marks only this issued client certificate revoked after confirmation. Do this only when intentionally ending the lab identity; a new identity is needed for subsequent successful tests. |
| 2 | <code>./easyrsa gen-crl</code> | Signs a new CRL containing the revoked serial. Revocation recorded in the CA database alone is not deployed enforcement. |
| 3 | <code>openssl crl -in pki/crl.pem -noout -lastupdate -nextupdate</code> | Prints CRL validity dates without dumping the full list, helping detect expired revocation material. |

Deploy the new public CRL to the server's configured crl-verify path, preserving readability after privilege drop. Disconnect the old client deliberately and prove a new connection using it is rejected; then prove a separately issued authorized client still works. A CRL update does not automatically end all existing sessions. Rollback from this experiment should never mean resurrecting an actually compromised identity; restore the disposable environment or issue a distinct new client.

Read the [OpenVPN 2.6 manual](https://openvpn.net/community-docs/community-articles/openvpn-2-6-manual.html) and [Easy-RSA documentation](https://easy-rsa.readthedocs.io/en/latest/) for installed-version semantics and stronger CA/CSR handling.

## 6. FTP: confine files instead of trusting a chroot switch (212.2)

For authenticated FTPS, provision the cert/key in Topic 212, create a dedicated lab account, and use a root-owned nonwritable chroot root with a separately writable upload subdirectory. Keep shell/login policy and allowed FTP users explicit. Configure local_root to that intended tree; do not allow a writable chroot root simply to suppress a startup/login error. Open control port21 plus only the selected passive range for intended lab clients. If NAT is present, the advertised passive address must be the client-reachable address. Test login, listing, upload, download, denial, and TLS verification independently.

For an isolated anonymous-download-only exercise, use a separate VM/configuration, public dummy files, no sensitive content, and no routed public listener:

~~~ini
anonymous_enable=YES
local_enable=NO
write_enable=NO
anon_root=/srv/ftp-public
anon_world_readable_only=YES
~~~

<!-- LINE-BY-LINE SERVICES-21 -->
| Line | Configuration | What it does |
|---:|---|---|
| 1 | <code>anonymous_enable=YES</code> | Allows the package's anonymous login behavior only in this lab's separate download service. |
| 2 | <code>local_enable=NO</code> | Disables reusable local-account credentials for this anonymous-only scenario. |
| 3 | <code>write_enable=NO</code> | Disables modifying FTP operations; this is not an upload service. |
| 4 | <code>anon_root=/srv/ftp-public</code> | Selects the provisioned root-owned public dummy dataset; verify actual chroot/user behavior using the installed vsftpd manual. |
| 5 | <code>anon_world_readable_only=YES</code> | Restricts anonymous downloads to world-readable files, in addition to filesystem and MAC policy. |

Expected result: an anonymous client can fetch an intentionally public dummy file but cannot upload, rename, delete, or escape the tree. For an upload-only policy, begin with a separate quarantine filesystem and no publication path; exercise anon_upload_enable, anon_mkdir_write_enable, write_enable, directory permissions, quotas, and no-download/no-listing requirements only after reading their exact interplay. A snippet cannot guarantee upload safety for every package/filesystem layout. Pure-FTPd's typical -E disables anonymous access, -A confines users, and -p selects passive ports; verify these with its installed manual rather than translating vsftpd options literally. See the [vsftpd project](https://security.appspot.com/vsftpd.html) and [Pure-FTPd documentation](https://www.pureftpd.org/project/pure-ftpd/).

## Acceptance: what counts as finishing these labs?

You can explain each supplied line, list prerequisites, show successful and denied paths, identify logs, and restore the previous state. Keep evidence privately. Syntax/content checks of this repository do not imply these multi-VM services have been executed in your environment. In particular, AD, CA, SMTP relay isolation, remote LDAP TLS, and service-account integration require an actual configured lab and runtime verification.
