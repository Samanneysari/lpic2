# LPIC-2 objective learning workbook

<!-- BEGIN BEGINNER FOUNDATION -->
Read the [foundations bridge](foundations.md) first. This workbook adds three explained situations to every official objective: a normal case, a comparison, and a failure case. These are learning examples, not live changes or real exam questions. Inline commands are read-only unless explicitly marked as changes. Use the linked topic for command/configuration tables and the guided supplements for larger workflows.

An objective is ready only when you can explain the mechanism, predict an example's result, diagnose a different failure, and restore the lab. Seeing its number in a checklist is not enough. Answers below are intentionally adjacent to examples; cover them when practicing retrieval.
<!-- END BEGINNER FOUNDATION -->

## Exam 201: capacity, kernel, boot, storage, networking, maintenance

### 200.1 Measure and troubleshoot resource usage

Purpose: distinguish a busy resource from the actual bottleneck. Utilization is how busy it is; saturation means work is waiting; errors mean operations failed. [Read Topic 200](exam-201/topic-200-capacity-planning.md).

1. CPU example: on a two-vCPU VM, a run queue of eight with consistently low idle CPU in `vmstat 1 5` suggests CPU contention. The arguments sample each second five times; the first report usually summarizes since boot. Do not diagnose from that first line alone.
2. Memory example: low free RAM with high available RAM and no sustained swap-in/out is different from memory pressure. `free -h` shows readable sizes; cache can be reclaimed. Sustained si/so plus latency is evidence to investigate, not automatic proof that adding swap fixes performance.
3. Storage example: df reports a full filesystem while du sees little data. An open deleted log still owns blocks; `sudo lsof +L1` selects open files with link count below one. Identify the writer and use its supported reopen procedure; deleting more files may not solve it.

Check: high load with idle CPU? Answer: inspect blocked I/O tasks, storage latency, per-core load, and cgroup limits before declaring a CPU shortage.

### 200.2 Predict future resource needs

Purpose: forecast when capacity or performance will fail and act before it does. [Read Topic 200](exam-201/topic-200-capacity-planning.md).

1. Growth example: 120 GiB free / 4 GiB net growth per day = 30 days to zero, assuming linear growth. A 20 GiB reserve changes the planning breakpoint to (120−20)/4 = 25 days. If procurement takes fourteen days, act no later than day eleven, preferably earlier.
2. Traffic example: 300 requests/second at 0.2 seconds mean response time gives roughly sixty concurrent requests by Little's law (concurrency = throughput × time) under stable conditions. This does not imply sixty worker processes: async servers, queues, and dependencies differ.
3. Resilience example: two equal nodes each serve 55% of a single node's measured safe capacity. Losing one requires 110% on the survivor, so normal low CPU is not sufficient headroom. Forecast peak and one-node-failure cases, using historical monitoring such as collectd or Nagios, not a single screenshot.

Check: seasonal traffic invalidates yesterday's linear forecast? Answer: segment trends, use peak percentiles and uncertainty bounds, record assumptions, and reforecast after changes.

### 201.1 Kernel components

Purpose: identify the kernel image, modules, configuration, and version relationships. [Read Topic 201](exam-201/topic-201-linux-kernel.md).

1. Version example: `uname -r` prints the running release; a newer file in /boot does not mean it is running. Match module files under /lib/modules to the release that actually booted.
2. Image example: bzImage is a kernel boot-image format; the name does not mean bzip2 compression. vmlinux is normally an uncompressed ELF image used for debugging/build output; distributions commonly install a compressed vmlinuz for boot.
3. Failure example: an external module built for an older kernel can fail with an invalid module format. Compare module metadata/vermagic, architecture, running release, and signature policy. Never resolve this by loading an untrusted arbitrary binary.

Check: why can a driver exist without appearing in lsmod? Answer: it may be compiled into the kernel, unused/unloaded, or not bound to that hardware.

### 201.2 Compile a kernel

Purpose: turn verified source and an intentional configuration into an installable kernel while retaining recovery. [Read Topic 201](exam-201/topic-201-linux-kernel.md).

1. Cleanup example: `make mrproper` changes the source tree and removes generated configuration/artifacts. Save an existing .config first. It belongs before copying the configuration you intend to build, not after.
2. Configuration example: `make oldconfig` updates an existing .config and asks about new options; `make menuconfig` offers an interactive menu. Disabling the root-storage driver can make the new kernel unbootable even if compilation succeeds.
3. Install example: modules_install installs modules; install behavior depends on distribution hooks. Creating initramfs and updating the boot menu may still be necessary. Choose the new entry for one trial with console access, leaving the old kernel available.

Check: compilation succeeds but Secure Boot rejects it? Answer: signing/trust enrollment and external modules must comply with the firmware/distribution policy; compilation alone does not authorize boot.

### 201.3 Runtime kernel management

Purpose: understand loaded drivers, device discovery, messages, and tunable kernel settings. [Read Topic 201](exam-201/topic-201-linux-kernel.md).

1. Module example: `modprobe --show-depends loop` displays dependency/load actions without loading them. modprobe normally resolves dependencies; insmod inserts one exact module file and does not perform the same resolution.
2. Parameter example: `sysctl net.ipv4.ip_forward` reads forwarding state. A privileged -w changes running state; a file in /etc/sysctl.d plus an intentional load makes a managed persistent setting. Loading all settings can change more than the one key you just edited.
3. Hardware example: a USB device is visible in lsusb but no application device exists. Inspect driver binding, udev events/rules, permissions, and kernel logs; device enumeration alone does not prove a working driver.

Check: should you unload a disk or network module to test it on your only remote host? Answer: no; use a disposable VM, console, known rollback, and a noncritical module.

### 202.1 Customize startup

Purpose: manage service units, dependency order, enablement, and boot targets. [Read Topic 202](exam-201/topic-202-system-startup.md).

1. Unit example: a drop-in under /etc/systemd/system overrides vendor settings without editing packaged files. daemon-reload rereads unit definitions; it does not automatically restart the workload or reread that application's own config.
2. State example: enabled means configured for activation by an enablement relationship, not necessarily running. active means running now. disabled units can still be started manually or through another dependency; masked units are blocked from normal activation.
3. Dependency example: After= establishes ordering if both units are started; it does not itself start the other unit. Wants= requests another unit but permits failure; Requires= creates a stronger dependency whose exact behavior also depends on ordering and unit lifecycle.

Check: why not use isolate over your only SSH session? Answer: switching targets can stop services/sessions immediately; use console and understand all affected units.

### 202.2 System recovery

Purpose: locate the broken boot stage and recover without damaging healthy data. [Read Topic 202](exam-201/topic-202-system-startup.md).

1. Boot-menu example: a new kernel fails; the old entry works. Compare the new command line, initramfs contents, root UUID, storage modules, and signatures rather than reinstalling every component.
2. Root example: encrypted LVM root is missing in early boot. Initramfs must contain the storage driver, encryption unlock support, LVM tools, and correct identifiers. A successful kernel load does not prove root discovery worked.
3. Filesystem example: rescue media auto-mounted the damaged partition. Unmount it before repairing with the correct type-specific tool. XFS uses xfs_repair, not an ext4 e2fsck workflow; back up recoverable data first.

Check: BIOS versus UEFI recovery commands identical? Answer: no; firmware mode, partition layout, EFI System Partition, Secure Boot, and distribution tooling determine the installation path.

### 202.3 Alternate bootloaders

Purpose: choose a loader compatible with firmware and deployment method. [Read Topic 202](exam-201/topic-202-system-startup.md).

1. BIOS network example: PXE firmware obtains network boot parameters and downloads a first-stage loader such as PXELINUX via TFTP. A menu points to kernel/initrd and may specify a network root. DHCP is address/boot discovery, TFTP is file transfer, and a usable root can require another protocol.
2. Optical example: ISOLINUX is associated with BIOS optical-media boot, while SYSLINUX traditionally serves FAT-based media and EXTLINUX Linux filesystems. These are not interchangeable filenames you can copy to any UEFI guest.
3. UEFI/embedded example: systemd-boot loads suitable EFI entries from the supported boot filesystem; U-Boot is common on embedded boards. rEFInd is a UEFI boot manager. Legacy LILO requires map updates after relevant changes; learn its role without replacing your working VM bootloader.

Check: network firmware never downloads the loader? Answer: inspect firmware mode, VLAN/connectivity, DHCP boot parameters, relay, TFTP reachability, and filename before troubleshooting the Linux kernel.

### 203.1 Operate filesystems

Purpose: attach storage to directory paths and manage persistent mounts and swap. [Read Topic 203](exam-201/topic-203-filesystems.md).

1. Mount example: mounting a filesystem on a nonempty directory hides existing files there until unmount; it does not delete them. `findmnt /srv/data` identifies the active source, type, and options so you inspect the right filesystem.
2. fstab example: its fields are source, mount point, type, options, dump flag, and fsck order. UUID avoids fragile device-name assumptions. Order zero disables boot-time checking; for typical ext filesystems root is one and other checked filesystems two. XFS follows its own tooling.
3. Swap example: swap creation, enabling now, and reboot persistence are different steps. `swapon --show` lists active swap; a line in fstab alone does not prove it activated. Sparse files, CoW filesystems, and encryption require filesystem-specific handling.

Check: a bad fstab stops boot? Answer: use console/recovery, fix the one entry and validate it; do not delete the entire mount policy.

### 203.2 Maintain filesystems

Purpose: use the correct filesystem's health, growth, and repair tools. [Read Topic 203](exam-201/topic-203-filesystems.md).

1. Growth example: extending a block device/LV does not necessarily grow its filesystem. ext4 commonly uses resize2fs; mounted XFS uses xfs_growfs against its mount point. Standard supported XFS tooling does not shrink a filesystem.
2. Integrity example: a Btrfs scrub checks checksummed data and can repair from valid redundant copies; a snapshot records a point-in-time tree. Neither replaces a separately stored backup against disk loss or destructive administration.
3. Device example: a SMART failure warning concerns underlying hardware, not merely file permissions. Check drive health alongside kernel errors, redundancy, backups, and replacement procedures; a clean SMART report does not guarantee a healthy drive.

Check: repair while a database writes? Answer: no; coordinate application-consistent backups and an offline repair/recovery window.

### 203.3 Filesystem options

Purpose: understand on-demand mounts, optical images, and block encryption. [Read Topic 203](exam-201/topic-203-filesystems.md).

1. AutoFS example: an indirect map mounts a share when /net/team is accessed and later expires idle mounts. Master map, map key, source, and options must agree. A hung remote server can make path access hang; automount is not network repair.
2. Image example: an ISO can be mounted read-only through a loop device to inspect content without writing it to a real disk. ISO9660, Rock Ridge, Joliet, and UDF address different media/name/metadata compatibility needs.
3. Encryption example: LUKS format creates metadata/key slots and destroys prior data accessibility; opening it creates a /dev/mapper name; filesystem creation then happens inside that mapping. Encryption protects stored data when keys are unavailable, not data from a compromised unlocked host.

Check: lose every unlock key? Answer: a metadata backup cannot magically recover a forgotten passphrase; preserve tested recovery material securely.

### 204.1 Software RAID

Purpose: combine devices for specified redundancy/performance properties. [Read Topic 204](exam-201/topic-204-storage.md).

1. Layout example: two 10 GiB disks provide about 10 GiB usable RAID1 capacity, but about 20 GiB RAID0. RAID0 loses the array if one member fails; RAID1 can survive one member failure in this two-disk example.
2. Parity example: three equal 10 GiB devices provide about 20 GiB usable RAID5; four provide about 20 GiB RAID6. Actual metadata/layout overhead reduces it. RAID5 tolerates one device loss, RAID6 two, but rebuild and correlated failures matter.
3. Failure example: /proc/mdstat shows a degraded mirror. Identify the failed member, verify backups and the replacement device, add the correct blank disk, and observe rebuild completion. Formatting the replacement by a guessed name can destroy the good disk.

Check: RAID is backup? Answer: no; deletion, corruption, ransomware, or whole-machine loss can affect every member.

### 204.2 Storage access

Purpose: understand local hardware, remote block devices, and multiple paths. [Read Topic 204](exam-201/topic-204-storage.md).

1. SSD example: fstrim tells supported storage which filesystem blocks are unused. It is not filesystem repair or a secure erase; thin storage, encrypted mappings, and device support affect behavior.
2. iSCSI example: an initiator connects to a target exposing a LUN, which appears as a block device. Authentication, discovery, login, persistence, and network isolation are separate concerns. CHAP authenticates but does not encrypt every data packet.
3. Multipath example: two paths can lead to the same LUN. Use the managed multipath device, not both raw paths as independent disks. Device identity/WWID, path state, zoning, masking, and timeout policy explain what happens when one path disappears.

Check: mount the same normal ext4 LUN read/write on two independent hosts? Answer: no; use supported cluster-aware storage/filesystem coordination or one writer.

### 204.3 LVM

Purpose: allocate block space flexibly while understanding the filesystem above it. [Read Topic 204](exam-201/topic-204-storage.md).

1. Layer example: disks/partitions become physical volumes; PVs supply a volume group; logical volumes take space from the VG. A filesystem is created on an LV, not on the VG name itself.
2. Extension example: a 5 GiB LV grows by 2 GiB only if the VG has suitable free extents. Verify LV and filesystem sizes separately after extension. Allocation policies and RAID/thin layouts can add constraints beyond one free-space figure.
3. Snapshot example: classic snapshot CoW space fills during heavy writes, making the snapshot unusable. Monitor origin write rate and snapshot usage; thin snapshots have different allocation behavior. Neither is a durable independent backup.

Check: can you shrink an LV first and fix the filesystem afterward? Answer: no; shrinking underlying blocks first truncates live filesystem data. Some filesystem types cannot shrink at all.

### 205.1 Basic networking

Purpose: configure link, address/prefix, route, and basic wireless access. [Read Topic 205](exam-201/topic-205-networking.md).

1. Subnet example: 10.20.0.10/24 reaches 10.20.0.20 directly through neighbor discovery; reaching 10.21.0.20 normally needs a route through a gateway. A gateway must be reachable on the relevant link unless a deliberate advanced design says otherwise.
2. Persistence example: adding an address with ip changes live state. After reboot, NetworkManager, systemd-networkd, or distribution configuration may replace it. Choose one owner and verify both current and persisted state.
3. Wireless example: discovering an SSID with iw does not authenticate you. Association, WPA/802.1X credentials, DHCP/static configuration, and routing are additional steps. Keep passwords out of shell history; use the supported manager's secure prompt.

Check: IPv6 uses arp? Answer: no; IPv6 Neighbor Discovery uses ICMPv6. Do not block all ICMPv6 and expect a functional network.

### 205.2 Advanced networking

Purpose: reason about multiple interfaces, policy routing, sockets, and packet evidence. [Read Topic 205](exam-201/topic-205-networking.md).

1. Policy example: a rule selects table 100 for traffic sourced from 10.20.0.10. That table needs appropriate connected and next-hop routes; merely adding a default route may fail if its gateway is unresolved in the selected table.
2. Socket example: `ss -lntp` shows numeric listening TCP ports and owning processes. A listener on 127.0.0.1:8080 is intentionally unreachable directly from the other VM, even though localhost curl works.
3. Packet example: repeated SYN packets with no reply bound the failure differently from a completed handshake followed by HTTP 403. Capture narrowly with tcpdump on authorized lab traffic; encrypted packets do not reveal the HTTP body without endpoint evidence.

Check: why can multihoming break only replies? Answer: compare return routes, source choice, policy rules, reverse-path filtering, NAT state, and upstream filtering; never blindly disable checks.

### 205.3 Network troubleshooting

Purpose: isolate one failing boundary rather than changing every network component. [Read Topic 205](exam-201/topic-205-networking.md).

1. Name example: getent uses NSS; dig asks DNS. An /etc/hosts override explains why one resolves while the other reports NXDOMAIN. Check configured resolver ownership before editing /etc/resolv.conf, which may be generated.
2. Transport example: ping can fail while HTTPS works because ICMP echo is filtered. A successful ping also does not prove TCP443, TLS identity, or HTTP application correctness. Use the actual service protocol with bounded timeouts.
3. IPv6 example: A works but AAAA points to an unreachable host. Test both families explicitly; deleting IPv6 globally conceals the wrong DNS/listener/firewall/route rather than diagnosing it.

Check: hosts.allow/deny always effective? Answer: no; TCP Wrappers work only for services built to consult them, and many current packages do not.

### 206.1 Build and install from source

Purpose: verify source, configure, compile, test, install, and retain an uninstall/upgrade plan. [Read Topic 206](exam-201/topic-206-maintenance.md).

1. Archive example: tar -xzf extracts gzip; -xjf uses bzip2; -xJf uses xz. List untrusted archive paths before extracting as a normal user into a dedicated empty directory.
2. Build example: configure --prefix=/usr/local chooses an administrative installation prefix; make builds; make check runs available tests. Targets are project-defined, so a project without check needs its own documented test procedure.
3. Patch example: a patch applies only against a compatible source tree. Dry-run first, review changes, and preserve the clean source. Build failures can indicate missing headers/compiler features, not a need to run the compiler as root.

Check: why prefer a supported distribution package when suitable? Answer: it supplies tracking, security updates, dependency management, and a supported lifecycle that a manual install must otherwise recreate.

### 206.2 Backups

Purpose: recover consistent data within defined time and data-loss bounds. [Read Topic 206](exam-201/topic-206-maintenance.md).

1. Objective example: RPO one hour means at most about an hour's data loss under the stated design; RTO two hours means restoration must meet a two-hour target. These require schedules, off-host copies, access, and actual timed restore evidence.
2. Mirror example: rsync --delete mirrors removal too. It can faithfully propagate accidental deletion; preview source/destination direction with --dry-run --itemize-changes and retain versions. A trailing slash on the source changes whether the directory itself or its contents are copied.
3. Consistency example: copying a live database's files is not necessarily a valid backup. Use application-native backup or coordinated quiescing/snapshot procedures, then restore into isolation and run application checks. A checksum proves bytes survived, not that the dataset was consistent.

Check: tape /dev/st versus /dev/nst? Answer: st commonly rewinds on close, nst does not; tape position, catalogs, media, and restore tooling must agree. Amanda, Bacula, Bareos, and BackupPC manage different centralized backup workflows.

### 206.3 Notify users

Purpose: communicate maintenance before, during, and after changes. [Read Topic 206](exam-201/topic-206-maintenance.md).

1. Login example: /etc/issue is normally a local pre-login banner; /etc/motd is commonly displayed after login. SSH pre-login banners require explicit sshd Banner configuration; issue.net is not automatically shown everywhere.
2. Session example: wall informs logged-in terminal users, not every browser/customer. Include host, UTC window, expected effect, owner, and alternate notification channel.
3. Cancellation example: a scheduled shutdown can be canceled; tell users cancellation occurred. A shutdown command is a real system action, not merely a message template, and belongs only in a controlled lab/change window.

Check: can banners expose internal topology? Answer: yes; keep public pre-login text minimal and send detailed plans through authenticated channels.

## Exam 202: network services and security

### 207.1 Basic DNS server configuration

Purpose: separate authoritative service from recursive caching and manage BIND safely. [Read Topic 207](exam-202/topic-207-dns.md).

1. Role example: an authoritative server answers for its zones; a recursive resolver obtains answers for approved clients. Exposing unrestricted recursion can enable reflection abuse. Restrict recursion/cache access independently of public authoritative answers.
2. Validation example: named-checkconf parses configuration; -z additionally test-loads primary zones. A syntax pass does not prove port53 is reachable over both UDP and TCP from the intended client.
3. Logging example: query logging helps investigate a bounded problem but can expose user behavior and generate large volumes. Limit scope, protect logs, and remove temporary debug policy.

Check: alternatives identical? Answer: dnsmasq commonly combines lightweight DNS/DHCP, PowerDNS has separate authoritative/recursive products, and djbdns is a historical alternative. Learn roles, not interchangeable configuration syntax.

### 207.2 DNS zones

Purpose: create correct forward/reverse records and understand delegation and transfer. [Read Topic 207](exam-202/topic-207-dns.md).

1. Name example: mail.realsam.ir. is absolute; missing the final dot in zone data can append the zone origin and produce mail.realsam.ir.realsam.ir. A CNAME owner cannot also carry ordinary A/MX data; MX targets should have address records rather than be aliases.
2. Timing example: a secondary sees no new record because the primary serial was not increased. NOTIFY prompts a check; it does not replace serial/version logic. TTL controls caching, not immediate universal propagation.
3. Reverse example: 10.20.0.40 corresponds to 40.0.20.10.in-addr.arpa; an A record alone does not create PTR. Delegation/glue live at the appropriate parent boundary, not merely any A record in a child zone.

Check: NXDOMAIN versus SERVFAIL? Answer: nonexistent name versus failure to obtain a usable answer; validate zone loading, delegation, reachability, and DNSSEC rather than assuming both mean missing A records.

### 207.3 DNS security

Purpose: limit privilege, restrict transfers, authenticate server exchanges, and distinguish signing from encryption. [Read Topic 207](exam-202/topic-207-dns.md).

1. TSIG example: matching shared keys authenticate permitted transfers/updates; IP allowlists alone do not prove peer identity. Restrict transfers to the intended key/peer policy and protect the key file. TSIG does not encrypt zone contents.
2. DNSSEC example: signatures and a valid chain of trust allow validating resolvers to detect forged data. A stale signature or wrong parent DS can cause SERVFAIL. DNSSEC is not confidentiality; DANE TLSA publishes TLS association information under DNSSEC's trust model.
3. Isolation example: a chroot changes the visible root directory but is not a full VM/security boundary. Ensure config, zones, keys, logs, libraries/devices as required, and service access exist inside it; retain the package's privilege/sandbox design.

Check: DNSSEC signing tools always run manually? Answer: no; managed key/signing policy may automate lifecycle. Know dnssec-keygen/signzone for the exam while avoiding conflicting manual and automatic ownership.

### 208.1 Apache

Purpose: configure host selection, file access, authentication, modules, and capacity. [Read Topic 208](exam-202/topic-208-http-services.md) and its [deep path](exam-202/topic-208/README.md).

1. Host example: two names share port80; ServerName/ServerAlias and the Host header select the virtual host. apachectl -S displays mapping/defaults. A dedicated IP virtual host differs from name-based selection.
2. Access example: Require valid-user checks authentication; Unix traversal/ACL and SELinux can still deny a file. htpasswd -c creates a new file and overwrites an existing one, so use it only for initial creation. Basic authentication needs HTTPS.
3. Capacity example: event MPM plus PHP-FPM differs from prefork with embedded mod_php. Match module compatibility and measured worker memory; raising MaxRequestWorkers can overload RAM and application/database capacity. mod_perl executes Perl inside Apache and needs its own module/runtime policy.

Check: .htaccess accepted automatically? Answer: only permitted override policy allows it; central configuration is easier to audit, and authorization section merging must be tested.

### 208.2 HTTPS

Purpose: configure TLS identity and trust, not just encryption. [Read Topic 208](exam-202/topic-208-http-services.md).

1. CSR example: generating a private key and CSR does not produce a trusted service certificate. A CA validates control/policy and issues the leaf; keep the private key private and include required SAN names.
2. SNI example: the same IP serves two HTTPS names. SNI selects the TLS host/certificate before HTTP Host is processed; SAN validation verifies the requested name. A correct HTTP document cannot fix a wrong certificate.
3. Chain example: leaf matches the name but a client reports unknown issuer. Serve the needed intermediates and establish explicit trust for a lab CA. Never replace verification with curl -k. Client-certificate CA configuration is distinct from the server's served intermediate chain.

Check: old SSL/protocol settings portable? Answer: no; use installed Apache/OpenSSL support and current vendor policy, then verify the live endpoint.

### 208.3 Squid

Purpose: provide a controlled forward proxy with ordered access rules, authentication, and bounded resources. [Read Topic 208](exam-202/topic-208-http-services.md).

1. ACL example: acl names a condition; http_access chooses allow/deny in order. An early allow all defeats a later restricted subnet. End with deny all and test an unauthorized client.
2. Tunnel example: CONNECT relays TCP bytes and must be limited to approved ports/destinations. A forward proxy can reach internal services too; controlling sources without destinations may be insufficient.
3. Cache example: HTTPS CONNECT is ordinarily opaque, not a cached decrypted HTTP response. cache_mem is not a cap on all Squid process memory. Size memory/disk/object policies and inspect access/cache logs instead of promising a universal cache hit.

Check: Basic proxy credentials safe on plain untrusted transport? Answer: no; protect transport/network and credential storage, and do not put reusable passwords in command history.

### 208.4 Nginx

Purpose: serve files and reverse-proxy controlled applications. [Read Topic 208](exam-202/topic-208-http-services.md).

1. Path example: root appends the request URI; alias replaces the matching location prefix. For /images/logo.png with alias /srv/media/, the file is /srv/media/logo.png, not /srv/media/images/logo.png.
2. Proxy example: proxy_pass http://backend preserves the relevant URI; with http://backend/ in a /api/ location the matched prefix is replaced. Test /api/item explicitly rather than assuming slash changes are cosmetic.
3. Reload example: nginx -t succeeds, then reload starts a new generation gracefully; long-lived connections may keep old workers. Confirm effective response and logs, not just systemctl's return status.

Check: forwarded client address trustworthy? Answer: only from explicitly trusted proxy paths after header sanitation; public input is a claim, not identity.

### 209.1 Samba

Purpose: share files/printers with SMB clients and understand standalone versus AD identities. [Read Topic 209](exam-202/topic-209-file-sharing.md) and [identity/service labs](guided-services.md).

1. Standalone example: Alice needs both the correct Unix identity/permissions and an enabled Samba credential for local-user authentication. valid users=@team authorizes a group but does not itself grant directory write permissions.
2. AD example: an AD member requires AD DNS, synchronized time, Kerberos, a successful machine join, and nonoverlapping idmap ranges. A local Alice and domain Alice are not automatically the same UID.
3. Client example: mount.cifs needs a mount point, matching protocol/security policy, and protected credentials. Never store passwords in a world-readable fstab. Printer shares also require spool access and functioning CUPS/print infrastructure.

Check: testparm clean but access denied? Answer: inspect effective account/group mapping, share rules, Unix/ACL permissions, SELinux, and server logs from the actual client request.

### 209.2 NFS

Purpose: export directories with explicit client and identity policy. [Read Topic 209](exam-202/topic-209-file-sharing.md).

1. Namespace example: exporting /srv/nfs as fsid=0 makes its child team visible as :/team in NFSv4. Without that chosen pseudo-root, use the server's full export path; do not copy a client path from another namespace design.
2. Identity example: root_squash maps client root to an anonymous identity, but ordinary UID values still matter under AUTH_SYS. Shared username spelling does not guarantee the same numeric UID; NFSv4 naming and Kerberos add their own identity requirements.
3. Protocol example: showmount queries the mount service and is useful for many NFSv3 layouts; it does not authoritatively describe every NFSv4-only namespace. Check version, exports, rpcinfo where relevant, 2049 reachability, active mount, and server/client logs.

Check: host allowlist encrypts NFS? Answer: no; consider supported Kerberos privacy (sec=krb5p), trusted networks, and firewall policy. Historical TCP Wrappers are not universal current enforcement.

### 210.1 DHCP

Purpose: assign coherent leases/options without disrupting another LAN. [Read Topic 210](exam-202/topic-210-client-management.md).

1. Lease example: DORA discovers servers, selects an offer, requests the lease, and acknowledges it. A reservation outside the dynamic pool avoids accidental overlap; verify the MAC/client identifier that this client actually uses.
2. Relay example: broadcasts do not normally cross routers. A relay forwards them and supplies subnet context (giaddr in DHCPv4); the server needs the matching subnet declaration and return reachability. Adding a pool alone does not create a working relay path.
3. IPv6 example: router advertisements supply default-router information; DHCPv6 is not the IPv4 DORA exchange and does not normally provide the default gateway. Managed/other flags, SLAAC, DNS options, and client support determine behavior.

Check: should you deploy ISC DHCP for a new production service because it is examined? Answer: no; ISC ended general maintenance in 2022. Learn dhcpd syntax in isolation; evaluate a supported implementation such as Kea for new deployments.

### 210.2 PAM and SSSD

Purpose: distinguish identity lookup, credential validation, account policy, and session setup. [Read Topic 210](exam-202/topic-210-client-management.md) and [guided services](guided-services.md).

1. Lookup example: getent finds Alice but login fails. NSS answered who Alice is; PAM/SSSD authentication may still fail because of credentials, TLS, account expiration, or access policy.
2. Control example: a required module's failure is remembered while the stack continues; requisite failure stops that stack early; sufficient success can return early if no previous required failure exists. Optional results normally do not determine success when other applicable modules exist. Extended controls are more specific.
3. Session example: pam_limits applies resource limits during session setup, not password verification. pam_listfile checks a configured list; pam_unix checks local account credentials; pam_sss delegates to SSSD. pam_cracklib is legacy password-quality coverage; many systems use pam_pwquality instead.

Check: edit common-auth over your only SSH session? Answer: no; use vendor policy tools where appropriate, keep console/root recovery, and test a separate noncritical PAM service first.

### 210.3 LDAP client usage

Purpose: search and modify directory entries under explicit authentication/access policy. [Read Topic 210](exam-202/topic-210-client-management.md).

1. Search example: a base search reads one entry; one-level searches immediate children; subtree searches descendants. A filter (uid=alice) matches an attribute; the search base determines where the filter is applied. Quote parentheses to prevent shell interpretation.
2. Modify example: LDIF dn identifies an entry; changetype: modify and replace: mail change one attribute. ldapadd creates entries rather than silently merging changes into existing entries; parent entries and required object-class attributes must exist.
3. Password example: ldappasswd -W prompts for the bind password; -S prompts for the new password. They are different secrets. Use verified LDAPS or required StartTLS (-ZZ), trusted CA configuration, and a least-privileged bind; never use a raw password argument.

Check: deleting a nonleaf entry? Answer: ordinary delete fails while children remain unless a supported explicit subtree-delete operation/policy is chosen; do not assume recursive deletion is harmless.

### 210.4 OpenLDAP server

Purpose: manage schema, data, configuration, and ordered ACLs safely. [Read Topic 210](exam-202/topic-210-client-management.md) and [guided services](guided-services.md).

1. Model example: a DN is an entry's location/name, not an ordinary user attribute. Object classes constrain allowed/required attributes; numeric OIDs identify schema elements. inetOrgPerson supports white-pages contact data; posixAccount adds Unix-account attributes but does not create the home directory automatically.
2. Configuration example: cn=config is a configuration directory distinct from application data such as dc=realsam,dc=ir. Use local SASL EXTERNAL over ldapi where the package authorizes it; discover database DNs rather than guessing {1}mdb.
3. ACL example: a password rule can allow self writes and anonymous auth checks while denying reads; later data rules allow authenticated reads but deny anonymous browsing. Order matters, and the configured database rootdn can bypass normal data ACLs, so test as an ordinary user too.

Check: slapcat output proves a recoverable service? Answer: no; protect the dump, also save cn=config/schema, restore offline into isolation with correct ownership, and verify authentication, ACLs, and indexes.

### 211.1 Email servers

Purpose: route and queue mail while preventing unauthorized relaying. [Read Topic 211](exam-202/topic-211-email.md) and [guided services](guided-services.md).

1. Destination example: mydestination means local domains; virtual alias domains rewrite recipients; virtual mailbox domains use their own delivery/storage. Do not list one domain in conflicting address classes. A map file does nothing until the relevant main.cf setting points to it and its lookup database is built where required.
2. Relay example: a narrowly trusted network may relay under mynetworks; arbitrary outsiders must not send through you to third-party domains. deny/reject policy belongs to the recipient/relay decision; TLS alone does not authenticate every sender.
3. Queue example: a deferred message has not necessarily been lost. Read its queue ID, reason, age, recipient, DNS and remote response before deleting/requeueing. A blocked outbound port25 cannot be fixed by modifying mailbox permissions.

Check: opportunistic SMTP TLS versus submission? Answer: server-to-server SMTP may use opportunistic TLS; authenticated client submission should enforce encryption and explicit authentication/relay policy. Sendmail/Exim are alternative MTAs, not IMAP servers.

### 211.2 Delivery filtering

Purpose: apply deterministic Sieve rules to incoming delivery without arbitrary shell execution. [Read Topic 211](exam-202/topic-211-email.md) and [guided services](guided-services.md).

1. Order example: fileinto Projects followed by stop prevents later rules from running. Put a universal size rejection first if it must apply to every message. Otherwise a large Project message can bypass it.
2. Action example: keep preserves normal delivery, fileinto selects a mailbox, redirect forwards, reject refuses with a reason, discard silently drops, and stop terminates evaluation. Declaring require enables needed extensions; unsupported extensions fail compilation.
3. Vacation example: vacation sends controlled auto-responses with duplicate/loop protections from the implementation. Activate the compiled script and delivery plugin, then test normal, list, and repeated messages. Editing a file alone does not prove it is active.

Check: sievec succeeds but mail unfiltered? Answer: verify delivery goes through the Sieve-enabled Dovecot LDA/LMTP, active script location, user permissions, and delivery logs. procmail is historical awareness, not Sieve syntax.

### 211.3 Mailbox access

Purpose: separate mailbox retrieval from SMTP transport/delivery. [Read Topic 211](exam-202/topic-211-email.md).

1. Protocol example: IMAP supports server-side folders/synchronization; POP3 often downloads messages with simpler access. Postfix accepting SMTP does not prove Dovecot authentication or mailbox access works.
2. Version example: Dovecot 2.3 snippets such as mail_location and ssl_cert are not a portable 2.4 configuration. Record dovecot --version, use the matching reference, and migrate renamed settings before reloading.
3. TLS example: verify the name/CA/chain on IMAPS993 or STARTTLS where configured; check the actual listener and login policy. A TCP connect or an OpenSSL client that ignores verification errors is not a successful trusted login test.

Check: auth succeeds but mailbox absent? Answer: inspect userdb home/UID/GID, delivery destination, Maildir versus mbox selection, ownership, namespaces, and logs. Courier is another mailbox-access implementation.

### 212.1 Routing and firewalling

Purpose: forward packets deliberately and apply explicit IPv4/IPv6 filter/NAT policy. [Read Topic 212](exam-202/topic-212-security.md).

1. Chain example: INPUT handles traffic addressed to the router, OUTPUT locally generated traffic, FORWARD transit traffic. Accepting INPUT443 does not allow a forwarded web connection.
2. NAT example: DNAT changes destination at the incoming boundary; SNAT/MASQUERADE changes source at the outgoing boundary. Filtering must permit the resulting forwarded flow; NAT alone is not access control. Replies depend on conntrack and routing.
3. Family example: IPv4 private ranges are 10/8, 172.16/12, and 192.168/16; IPv6 has unique-local fc00::/7 (commonly locally assigned fd00::/8) and link-local fe80::/10. An IPv4 rule does not automatically filter IPv6. Save, review, and restore both families according to the selected owner/tooling.

Check: change default DROP before allow rules over SSH? Answer: unsafe; use console, a tested rollback, clean lab assumptions, allow rules first, and remote validation. Avoid mixed iptables/nftables/firewalld owners.

### 212.2 FTP

Purpose: understand FTP's two connections and confine authenticated/anonymous access. [Read Topic 212](exam-202/topic-212-security.md) and [guided services](guided-services.md).

1. Mode example: passive FTP has the client open the data connection to the server's selected port; active FTP has the server connect back. Login working with directory listing timing out often means the data path or advertised NAT address is wrong.
2. TLS example: enabling ssl support alone is not a complete enforcement policy. Require encrypted local logins and data, provision a trusted name-matching cert/key, and open only the selected passive range. FTPS is not SSH-based SFTP.
3. Anonymous example: an upload drop needs no listing/download/execution, bounded quota, scanning, and separation from published files. A writable chroot root or a publicly executable upload path is not an acceptable shortcut. Pure-FTPd offers anonymous-only/disable-anonymous/chroot and passive-port options; inspect the installed manual because flags/package defaults differ.

Check: anonymous download permission means upload should be allowed? Answer: no; these are separate policies and uploaded material must not be published automatically.

### 212.3 SSH

Purpose: authenticate host and user, control login, and understand tunnels. [Read Topic 212](exam-202/topic-212-security.md).

1. Trust example: the server host key identifies the machine; your user key proves an account credential. Verify the host fingerprint through a trusted channel; blindly deleting known_hosts after a warning can hide impersonation.
2. Policy example: disable password/root login only after testing the intended normal-user key in a second connection. Check effective Match-block settings and syntax before reload; retain console and the old session.
3. Tunnel example: local forwarding listens on the client and connects from the server to the target; remote forwarding listens on the server and connects from the client; dynamic forwarding provides a SOCKS proxy. Bind local listeners to loopback and limit destinations; a tunnel can cross a firewall trust boundary.

Check: a passphrase-protected key is a login password? Answer: no; it encrypts local private-key material. Agents cache authorized use; agent forwarding carries additional risk and is not needed for every jump-host design.

### 212.4 Security tasks

Purpose: maintain a supported system, reduce exposure, detect changes, and handle evidence. [Read Topic 212](exam-202/topic-212-security.md).

1. Scan example: a port scan compares intended and actual reachable services only on your authorized VM. nmap results do not prove an application is secure; firewall drops, listener binding, versions, and vantage point affect results.
2. Detection example: fail2ban reacts to observed log patterns; wrong log backend or trusted proxy attribution can ban the wrong address. File-integrity monitoring needs a trusted baseline; Snort detects network patterns, while OpenVAS/Greenbone performs vulnerability assessment. These have different evidence and limits.
3. Patch example: read distribution advisories/CERT and upstream notices, map affected installed versions/features, test patches, deploy with rollback and restart/reboot planning, then validate. Historic Bugtraq terminology in objectives is not a current subscription strategy.

Check: suspected root compromise fixed by removing one file? Answer: no; preserve evidence, escalate under the incident plan, revoke exposed credentials, and restore host trust through a supported rebuild/recovery process.

### 212.5 OpenVPN

Purpose: authenticate peers and carry explicitly routed traffic through a protected tunnel. [Read Topic 212](exam-202/topic-212-security.md) and [guided services](guided-services.md).

1. Identity example: each client gets a unique certificate/key; verify the server role and expected name, trust the intended CA, and protect control-channel keys. The CA private key does not belong on every VPN endpoint.
2. Routing example: the tunnel comes up but the LAN is unreachable. Add the intended client route, server forwarding/filter policy, and LAN return route (or intentional NAT). A working handshake does not create every application route.
3. Revocation example: revoke one lost client's certificate and generate/deploy a readable current CRL. Test a new connection with the revoked identity, and terminate existing sessions deliberately; revocation is not guaranteed to instantly disconnect an already established session.

Check: keepalive 10 120 means 120 Nginx connections? Answer: no; it is ten-second peer pings with a pushed 120-second client inactivity timeout, doubled on the server. Measure MTU/DNS/time/cipher compatibility before changing security settings.

## Completion evidence

For each objective, keep a short report: mechanism explained without copying, one normal result, one diagnosed failure, exact version/environment, safe rollback, and a different example solved unaided. Use the [lab catalogue](../labs/README.md) and [questions](../practice/questions.md), but do not treat short recall answers as a substitute for this evidence.

This workbook paraphrases the [official version 4.5 objectives](https://www.lpi.org/our-certifications/exam-201-202-objectives/). It distinguishes historical exam tools from recommended modern operational practice. Check upstream documentation and vendor support for your installed versions.
