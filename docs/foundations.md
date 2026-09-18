# Linux foundations bridge: start here

<!-- BEGIN BEGINNER FOUNDATION -->
Linux is an operating system: it manages hardware and gives programs a controlled way to use it. The kernel is its central component. A distribution combines that kernel with tools, packages, and default configuration. A shell is a program that reads your commands; a terminal is the interface in which you use it.

This bridge teaches the prerequisites used in this guide. It is not the entire LPIC-1 syllabus. If the exercises below are difficult, work through the [LPIC-1 course](https://github.com/Samanneysari/lpic1_document) before attempting kernel, boot, storage, or authentication changes.
<!-- END BEGINNER FOUNDATION -->

## 0. Build a place where mistakes are recoverable

Install one Debian-family VM and one RHEL-family VM from official installation media. Give each roughly two CPUs, 2–4 GiB RAM, and a 25 GiB system disk; increase resources when a lab needs them. Create a normal user with sudo access. Learn to open the VM console before depending on SSH.

Use a NAT adapter for package downloads and a separate internal/host-only adapter for service labs. An internal network connects lab guests only; a host-only network can also include the host. A bridged adapter puts the guest on your real LAN: do not use it for DHCP or routing experiments. Disable the hypervisor's DHCP on the lab segment before running your own DHCP server. Keep management access separate.

Take a powered-off baseline snapshot. Add new empty virtual disks for RAID, LVM, encryption, and filesystem labs. Identify them by size and serial, not just a remembered /dev/sdb name. Never run formatting commands on the system disk. Snapshots help recover experiments but are not independent backups.

Choose your own isolated lab addresses. The course uses 10.20.0.10 for a server and 10.20.0.20 for a client. Assign these only to your lab network. Resolve course hostnames in lab DNS or test individual web requests with curl --resolve. Do not send mail, certificate requests, scans, or updates to a public realsam.ir host merely because it appears in an example.

### Example A: identify the machine before changing it

~~~bash
whoami
cat /etc/os-release
uname -r
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
~~~

<!-- LINE-BY-LINE FOUNDATIONS-01 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>whoami</code> | Prints your current effective username. If it says root, switch back to your normal account before ordinary practice. |
| 2 | <code>cat /etc/os-release</code> | Prints the distribution's identity and version. Use this to choose Debian versus RHEL instructions. |
| 3 | <code>uname -r</code> | Prints the running kernel release, not the distribution version. Installed and running kernels can differ. |
| 4 | <code>lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS</code> | Lists block devices with selected columns. Locate the disk containing / and keep it out of destructive labs. Older lsblk may require MOUNTPOINT instead of MOUNTPOINTS. |

Expected result: you can name your user, distribution, kernel, and system disk. If these differ from the worksheet, stop and adapt the worksheet.

## 1. Read a command instead of memorizing its shape

A command usually contains a program name, options, and arguments. In `ls -l /etc`, ls is the program, -l selects a detailed listing, and /etc is the path to inspect. Options are case-sensitive. Long options often begin with two hyphens. The dollar sign printed in tutorials is usually a prompt, not text you should type. Never paste an unexplained command from the Internet.

### Example B: make a private practice directory

~~~bash
mkdir -p "$HOME/lpic2-practice"
cd "$HOME/lpic2-practice"
pwd
ls -la
~~~

<!-- LINE-BY-LINE FOUNDATIONS-02 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>mkdir -p "$HOME/lpic2-practice"</code> | Creates a directory inside your home. -p also creates missing parents and accepts an existing directory. Quoting keeps a path containing spaces together. HOME is read, never reassigned. |
| 2 | <code>cd "$HOME/lpic2-practice"</code> | Changes this shell's working directory; it does not move files. |
| 3 | <code>pwd</code> | Prints the absolute path of the working directory. Verify it before any relative-path operation. |
| 4 | <code>ls -la</code> | Shows a detailed listing (-l) including hidden names (-a). Dot means this directory; two dots mean its parent. |

An absolute path starts with /. A relative path starts from your working directory. The path / is the filesystem root; /root is a particular user's home. /etc holds system configuration, /var holds changing data, /usr holds much installed software, /run holds runtime state, and /proc exposes live kernel/process information rather than ordinary stored files.

## 2. Create, copy, inspect, and edit text

Use a normal account for these examples, in the directory above. The output redirection operator > creates or truncates a file. It can destroy its previous contents. >> appends instead. A successful command may print nothing.

### Example C: create a small service worksheet

~~~bash
printf 'host=server1\nport=443\n' > service.txt
cp -i service.txt service.before.txt
nl -ba service.txt
nano service.txt
diff -u service.before.txt service.txt
~~~

<!-- LINE-BY-LINE FOUNDATIONS-03 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>printf 'host=server1\nport=443\n' &gt; service.txt</code> | Writes two lines; each \n becomes a newline. > replaces service.txt if it exists. This is a worksheet, not a live service config. |
| 2 | <code>cp -i service.txt service.before.txt</code> | Copies the worksheet and asks before overwriting an existing destination. The copy is your comparison/rollback source. |
| 3 | <code>nl -ba service.txt</code> | Prints all lines with numbers, including empty lines. Numbers shown by nl are not stored in the file. |
| 4 | <code>nano service.txt</code> | Opens a text editor. Change server1 to server2; use Ctrl+O then Enter to save and Ctrl+X to leave. Install nano if your VM lacks it, or use an editor you know. |
| 5 | <code>diff -u service.before.txt service.txt</code> | Shows a unified comparison. A minus line is old content; a plus line is new. Exit status 1 means differences, not a broken command. |

Expected result: only the host value changes. Restore by copying the before file back. On real configuration, make the backup outside included configuration directories so it is not accidentally loaded as another active config.

## 3. Understand streams, pipes, quoting, and exit status

Programs normally have standard input (data in), standard output (normal data out), and standard error (diagnostics out). A pipe connects the output of one command to the input of the next. It does not automatically include error output. A backslash at the end of a physical line continues a command: there must be no space after it.

Single quotes preserve text literally. Double quotes allow variable and command expansion while keeping the result one argument. `$(...)` runs a command and substitutes its output. `*` is expanded by the shell into matching filenames unless quoted. Understand that expansion before using a privileged command.

### Example D: filter a known file and inspect success

~~~bash
grep '^port=' service.txt | cut -d= -f2
grep '^missing=' service.txt
printf 'previous status=%s\n' "$?"
printf 'normal\n' > stdout.txt
ls ./no-such-lab-file 2> stderr.txt
cat stderr.txt
~~~

<!-- LINE-BY-LINE FOUNDATIONS-04 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>grep '^port=' service.txt &#124; cut -d= -f2</code> | grep selects lines starting with port=; the pipe feeds them to cut, which splits at = and prints field 2. Expect 443. |
| 2 | <code>grep '^missing=' service.txt</code> | Looks for a key that does not exist. No match prints nothing and returns status 1. |
| 3 | <code>printf 'previous status=%s\n' "$?"</code> | Prints the immediately preceding command's status. $? changes after every command, so check it immediately. Zero usually means success. |
| 4 | <code>printf 'normal\n' &gt; stdout.txt</code> | Sends standard output to a file rather than the terminal. |
| 5 | <code>ls ./no-such-lab-file 2&gt; stderr.txt</code> | Deliberately lists a nonexistent lab path and writes stream 2, standard error, to a separate file. |
| 6 | <code>cat stderr.txt</code> | Displays the captured error so you can distinguish a diagnostic from empty normal output. |

In Bash, a pipeline normally returns the last command's status. For scripts where an earlier failure must count, consider `set -o pipefail`; it changes error handling and is not a substitute for inspecting each stage. Do not redirect diagnostics away while learning.

## 4. Use documentation and search safely

### Example E: ask the installed program what it supports

~~~bash
ls --help
man ls
find . -maxdepth 1 -type f -name '*.txt' -print
grep -n '^host=' service.txt
~~~

<!-- LINE-BY-LINE FOUNDATIONS-05 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>ls --help</code> | Prints a short option reference for the installed version. |
| 2 | <code>man ls</code> | Opens the local manual. Use / followed by text to search, n for the next match, and q to leave. Minimal images may need manual packages installed. |
| 3 | <code>find . -maxdepth 1 -type f -name '*.txt' -print</code> | Searches only this directory, selects regular files whose names end in .txt, and prints paths without deleting anything. Quoting the pattern leaves matching to find, not the shell. |
| 4 | <code>grep -n '^host=' service.txt</code> | Prints matching lines and their line numbers. The ^ anchor means start of line. |

Prefer read-only inspection first. `find ... -delete`, `rm`, and commands containing --delete are not harmless search commands.

## 5. Know who is allowed to touch a file

Each file has an owner, a group, and permissions for owner/group/others. Read, write, and execute are different rights. For directories, read lists names, execute traverses the path, and write permits changing directory entries. A readable file is still inaccessible if a parent directory cannot be traversed. Deleting a file normally depends on the parent directory, not the file's write bit.

In octal modes, read is 4, write is 2, and execute is 1; add them for each class. 640 means owner read/write, group read, others none. Never use 777 to conceal a permissions problem. SELinux/AppArmor and ACLs can add rules beyond these bits.

### Example F: protect a harmless secret worksheet

~~~bash
printf 'this is not a real password\n' > private.txt
chmod 600 private.txt
stat -c '%U %G %a %n' private.txt
id
namei -l "$PWD/private.txt"
~~~

<!-- LINE-BY-LINE FOUNDATIONS-06 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>printf 'this is not a real password\n' &gt; private.txt</code> | Creates dummy data, not an actual credential. Never put real secrets into a public exercise report. |
| 2 | <code>chmod 600 private.txt</code> | Gives the owner read/write access and removes group/other access; applies only to this file. |
| 3 | <code>stat -c '%U %G %a %n' private.txt</code> | Prints owner, group, numeric mode, and filename. Expect mode 600. |
| 4 | <code>id</code> | Prints your numeric identity and group memberships used in permission checks. |
| 5 | <code>namei -l "$PWD/private.txt"</code> | Displays ownership and permissions of each path component, helping locate a blocked parent directory. |

## 6. Understand sudo, users, and groups

sudo authorizes a command to run as another identity, usually root. It is not part of the command's business logic, and it does not elevate redirections performed by your original shell. Use sudo for the smallest necessary operation; do not remain in a root shell during ordinary practice.

### Example G: inspect identities without changing login policy

~~~bash
getent passwd "$USER"
getent group
sudo -l
sudo -u nobody id
~~~

<!-- LINE-BY-LINE FOUNDATIONS-07 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>getent passwd "$USER"</code> | Looks up your account through NSS. Its colon-separated fields include name, password marker, UID, GID, comment, home, and login shell. It does not print the shadow password hash. |
| 2 | <code>getent group</code> | Lists groups through configured identity sources, which may include remote directories. |
| 3 | <code>sudo -l</code> | Lists operations your sudo policy permits; it may ask for your own password. |
| 4 | <code>sudo -u nobody id</code> | Runs only id as nobody to demonstrate a different effective identity. If policy rejects this, do not bypass it. |

User management changes persist. Practice adding/removing accounts only in a VM; do not edit /etc/passwd or PAM files by hand to repair an unexplained login issue. A new supplementary group membership normally requires a fresh session before applications see it.

## 7. Install packages from the correct distribution

A package is software plus metadata managed by the distribution. A repository supplies packages and trusted metadata. Do not add arbitrary third-party repositories to make one tutorial command work. Package signatures and official source verification matter.

### Example H: Debian-family tools (choose only this family)

~~~bash
apt-cache policy curl
sudo apt-get update
sudo apt-get install curl
dpkg-query -W curl
~~~

<!-- LINE-BY-LINE FOUNDATIONS-08 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>apt-cache policy curl</code> | Shows installed/candidate versions and their repository origins. |
| 2 | <code>sudo apt-get update</code> | Refreshes package indexes; it does not upgrade every installed package. Requires access to configured repositories. |
| 3 | <code>sudo apt-get install curl</code> | Installs curl and required dependencies after presenting the planned transaction. Read the prompt before accepting. |
| 4 | <code>dpkg-query -W curl</code> | Reports the installed package version for your lab record. |

### Example I: RHEL-family tools (alternative, not the next step)

~~~bash
dnf info curl
sudo dnf install curl
rpm -q curl
rpm -ql curl
~~~

<!-- LINE-BY-LINE FOUNDATIONS-09 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>dnf info curl</code> | Shows package information from available metadata. |
| 2 | <code>sudo dnf install curl</code> | Resolves and installs curl from configured repositories after confirmation. |
| 3 | <code>rpm -q curl</code> | Queries the installed curl version; it does not download or install it. |
| 4 | <code>rpm -ql curl</code> | Lists files owned by the installed package, helping locate documentation and binaries. |

## 8. Separate a process, a service, and a socket

A process is a running program instance with a PID. A service is a managed workload, often comprising several processes. A socket is a communication endpoint. An active service need not listen on the address/port you expect. Enabling a service affects future boots; starting it affects this boot; reload asks it to reread configuration if supported; restart stops and starts it.

### Example J: inspect before restarting anything

~~~bash
ps -eo pid,ppid,user,stat,comm --sort=pid
systemctl --failed --no-pager
systemctl list-unit-files --type=service --no-pager
sudo ss -lntup
sudo journalctl -b -p warning --no-pager -n 30
~~~

<!-- LINE-BY-LINE FOUNDATIONS-10 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>ps -eo pid,ppid,user,stat,comm --sort=pid</code> | Lists processes with process ID, parent ID, owner, state, and short command name, sorted by PID. It avoids printing potentially sensitive full arguments. |
| 2 | <code>systemctl --failed --no-pager</code> | Lists failed units without an interactive pager. Zero failed units does not prove every application works. |
| 3 | <code>systemctl list-unit-files --type=service --no-pager</code> | Shows installed service-unit files and enablement states, not just running processes. |
| 4 | <code>sudo ss -lntup</code> | Shows listening TCP/UDP sockets: -l listening, -n numeric addresses, -t TCP, -u UDP, -p process ownership. Root access reveals ownership otherwise hidden. |
| 5 | <code>sudo journalctl -b -p warning --no-pager -n 30</code> | Reads the last thirty warning-or-more-severe journal entries from the current boot. Do not publish logs without checking for secrets. |

For a specific installed service, use systemctl status followed by journalctl -u with its exact unit name. A validator succeeds before reload, not after a failed reload. Keep a second SSH session and console available when changing SSH or authentication.

## 9. Distinguish memory, disk capacity, and disk activity

RAM is volatile working memory; a filesystem stores files; swap allows some memory pages to be moved out of RAM. Cached RAM can be useful and reclaimable. A filesystem can run out of bytes or inodes (file metadata slots). High disk activity and a full disk are different problems.

### Example K: establish a baseline

~~~bash
free -h
df -hT
df -ih
du -sh "$HOME/lpic2-practice"
findmnt /
~~~

<!-- LINE-BY-LINE FOUNDATIONS-11 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>free -h</code> | Prints memory/swap figures in readable units. Compare available memory rather than treating all cache as wasted RAM. |
| 2 | <code>df -hT</code> | Shows mounted filesystem byte usage and filesystem type. It does not list individual large files. |
| 3 | <code>df -ih</code> | Shows inode usage separately; many tiny files can exhaust inodes before bytes. |
| 4 | <code>du -sh "$HOME/lpic2-practice"</code> | Summarizes space used by reachable practice files. It can differ from df because df also counts other data and deleted-but-open files. |
| 5 | <code>findmnt /</code> | Shows the source and options of the root mount; do not format that source in a lab. |

## 10. Learn the network vocabulary

A link connects interfaces. A MAC address identifies a link-layer endpoint; an IP address is used for routing. A /24 IPv4 prefix identifies 24 network bits: 10.20.0.10/24 and 10.20.0.20/24 are on the same subnet. An IPv6 /64 is common for LANs but IPv6 does not use IPv4 broadcast/ARP. A route chooses the next hop and interface. A default route handles destinations with no more specific route.

DNS maps names to records; it does not create a route or open a firewall. TCP establishes a connection and retransmits lost data. UDP sends datagrams without TCP's connection/retransmission behavior. A port identifies a protocol endpoint, not an automatic proof of which application is there. 127.0.0.1 and ::1 are loopback: a client using them talks to itself, not another VM.

### Example L: troubleshoot from the bottom upward

~~~bash
ip -br link
ip -br address
ip route
ip -6 route
ip route get 10.20.0.20
getent hosts files.realsam.ir
~~~

<!-- LINE-BY-LINE FOUNDATIONS-12 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>ip -br link</code> | Gives a brief summary of interfaces and link states. An UP administrative flag alone does not prove a working physical path. |
| 2 | <code>ip -br address</code> | Summarizes addresses assigned to interfaces. Check prefix and chosen lab adapter. |
| 3 | <code>ip route</code> | Prints the main IPv4 route table by default; this is not the IPv6 table. |
| 4 | <code>ip -6 route</code> | Explicitly prints IPv6 routes. |
| 5 | <code>ip route get 10.20.0.20</code> | Asks the kernel which route/interface/source it would choose for the client. It does not send a connectivity test packet. |
| 6 | <code>getent hosts files.realsam.ir</code> | Resolves the lab name through NSS, including /etc/hosts if configured. Expect your lab server address; stop if it resolves to an unintended public host. |

Read [distribution notes](distribution-notes.md) before changing persistent network settings. ip address add and ip route add change running state, not necessarily reboot configuration. Do not run several competing network managers on one interface.

## 11. Back up, restore, and verify a small dataset

A backup must survive the failure you are protecting against. A same-disk copy is useful for this exercise, but cannot survive disk loss. A tar archive is not automatically encrypted. Do not archive credentials into an unprotected location.

### Example M: test restoration instead of trusting a filename

~~~bash
tar -czf worksheet-backup.tar.gz service.txt private.txt
tar -tzf worksheet-backup.tar.gz
mkdir -p restore-check
tar -xzf worksheet-backup.tar.gz -C restore-check
cmp service.txt restore-check/service.txt
~~~

<!-- LINE-BY-LINE FOUNDATIONS-13 -->
| Line | Command | What it does |
|---:|---|---|
| 1 | <code>tar -czf worksheet-backup.tar.gz service.txt private.txt</code> | Creates (-c) a gzip-compressed (-z) archive named by -f, containing two relative paths. It overwrites an archive with the same name. Dummy private.txt is not a real secret. |
| 2 | <code>tar -tzf worksheet-backup.tar.gz</code> | Lists (-t) archive contents without extracting; inspect paths before trusting an archive. |
| 3 | <code>mkdir -p restore-check</code> | Creates a separate restoration destination. Ensure it contains no valuable existing files. |
| 4 | <code>tar -xzf worksheet-backup.tar.gz -C restore-check</code> | Extracts (-x) the gzip archive inside restore-check (-C). Never extract an unknown archive as root. |
| 5 | <code>cmp service.txt restore-check/service.txt</code> | Compares the two files byte-for-byte. Silence and status zero mean they match; a file existing alone would not prove this. |

## 12. Use a repeatable learning loop

For each objective: explain the purpose in your own words, predict the result, run the safe lab step, record evidence, introduce one reversible error, diagnose it, restore, and explain why the repair worked. Keep a private notebook with versions, timestamps, exact commands, expected/actual output, and rollback. Remove credentials from shared reports.

### Readiness exercises

1. Create an additional key in service.txt without overwriting the existing keys. Explain > versus >>.
2. Make private.txt owner-readable only and show how you confirmed its mode.
3. Find a .txt file without letting the shell expand the filename pattern.
4. Explain why sudo before a command does not grant permission to its caller's > redirection.
5. Show whether the VM has an IPv6 default route. Explain why ip route alone cannot answer this.
6. Explain why service active, socket listening, and remote application success are three separate checks.
7. Restore the dummy dataset into a new directory and prove its contents match.

### Answer guide

1. Append with >> or edit carefully, then compare against a backup; > truncates existing content.
2. Use mode 400 if strictly read-only is required, then stat. Mode 600 additionally permits owner writes.
3. Quote the pattern as in Example E; the search tool receives *.txt literally.
4. The shell opens the file before executing sudo. An explicitly privileged shell or appropriately privileged tee must perform the write; neither removes overwrite risk.
5. Inspect ip -6 route and look for a default entry. It can legitimately be absent in an IPv4-only lab.
6. The process may be running with no listener, the listener may be bound only to loopback, and a reachable listener may still serve an incorrect application response.
7. List the archive, extract into a separate empty path, compare files, and verify permissions. Real service restore also requires application-consistency and remote validation.

Next: [objective learning workbook](objective-workbook.md), then [Topic 200](exam-201/topic-200-capacity-planning.md). Local manuals and [GNU Coreutils documentation](https://www.gnu.org/software/coreutils/manual/coreutils.html) explain the basic file/process tools; the [systemd manuals](https://www.freedesktop.org/software/systemd/man/latest/) explain units and journal behavior.
