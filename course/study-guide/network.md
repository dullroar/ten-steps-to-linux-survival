# Study Guide: The Whole Wide World (network)

This file belongs to *Ten Steps to Linux Survival Study Guide*, the
companion of the book *Ten Steps to Linux Survival*. The route through
all the units is in *Ten Steps to Linux Survival Curriculum*
([curriculum](../curriculum.md)). Each unit below follows one section of
the chapter "The Whole Wide World".

## How to use this guide

Work each unit in four moves: predict, run, observe, explain. Write your
prediction down before you press Enter. Then run the commands, compare
what you see with your prediction, and explain every difference in one
sentence.

**Two kinds of prompt.** A block labeled *Host shell* is typed on your
own computer, in the book directory. A block labeled *Container Bash* is
typed at the Bash prompt inside the practice lab. A block labeled
*Output* shows what you should see.

**The lab has no outside network.** The book's examples use public names
such as `google.com`, `www.yahoo.com` and `foocorp.com`. Inside the
practice lab these names point to small stand-in servers on the lab
itself (for example `127.0.0.2`). The commands are the ones printed in the
book, and the replies have the same shape, but nothing leaves the lab and
no real web site is contacted. The second computer in the SSH examples
(`remotehost`, `remoteserver`, `mysite.com`) is another container on a
private lab network. Everything is disposable: `exit` removes it, and
nothing touches your own computer.

**Start the network lab** (host shell):

```bash
bash exercises/linux/env/docker.sh shell network
```

Inside it, `lab list network` lists the lessons. `lab prepare network
LESSON` sets up the starting state of a lesson. It is safe to repeat.

**Variable output.** Times, byte counts, dates, process numbers, host
fingerprints and the 172.x address of the peer differ on your machine.
Each unit says which parts differ.

**Learning log.** After each unit, add one line to your own notes:
the unit ID, your prediction, what you saw, and one sentence that
explains the difference. Keep the commands that surprised you.

## Unit U-Step07: Ping, Ctrl-C and Replies {#u-step07}

**Book:** *Ten Steps to Linux Survival*, [The Whole Wide World](../../Step07.md#the-whole-wide-world)

**Objective:** Send test packets to a name and to your own machine, stop
a running `ping` with Ctrl-C, and read the packet counts in the summary.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network clean
cd ~/practice
```

**Predict:** `ping 127.0.0.1` never stops on its own. After you press
Ctrl-C, how many packets do you expect to be received, compared with the
number transmitted? Write down a number for the packet loss.

**Trace:** Covers C-Step07-001 (a name that the lab answers with
`127.0.0.2`) and C-Step07-006 (your own machine, stopped with Ctrl-C).
Press Ctrl-C after about three reply lines.

*Container Bash:*

```bash
ping www.yahoo.com
```

*Output:*

```text
PING www.yahoo.com (127.0.0.2) 56(84) bytes of data.
64 bytes from 127.0.0.2: icmp_seq=1 ttl=64 time=0.051 ms
64 bytes from 127.0.0.2: icmp_seq=2 ttl=64 time=0.030 ms
64 bytes from 127.0.0.2: icmp_seq=3 ttl=64 time=0.116 ms
^C
--- www.yahoo.com ping statistics ---
3 packets transmitted, 3 received, 0% packet loss, time 2034ms
rtt min/avg/max/mdev = 0.030/0.065/0.116/0.036 ms
```

The times, the `ttl` value and the number of replies depend on how long
you wait. The address `127.0.0.2` is the lab stand-in for the public
address the book shows.

**Vary:** Ask for exactly two or three packets with `-c`, so that no
Ctrl-C is needed (C-Step07-002, C-Step07-003, C-Step07-004,
C-Step07-005). Then press Ctrl-C yourself on your own machine (C-Step07-006).

*Container Bash:*

```bash
ping -c 2 127.0.0.1
ping -c 3 127.0.0.1
ping 127.0.0.1
```

**Expect:** The first command prints two `bytes from 127.0.0.1` lines and
`2 packets transmitted, 2 received, 0% packet loss`. The second prints
three lines and `3 packets transmitted, 3 received`. The third runs until
you press Ctrl-C, then prints `--- 127.0.0.1 ping statistics ---`.

*Output:*

```text
PING 127.0.0.1 (127.0.0.1) 56(84) bytes of data.
64 bytes from 127.0.0.1: icmp_seq=1 ttl=64 time=0.044 ms
64 bytes from 127.0.0.1: icmp_seq=2 ttl=64 time=0.028 ms

--- 127.0.0.1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1013ms
rtt min/avg/max/mdev = 0.028/0.036/0.044/0.008 ms
```

**Diagnose:** If `ping` cannot resolve `www.yahoo.com`, you are not
inside the network lab: leave with `exit` and start it with the host
command above. If `ping` never ends, press Ctrl-C (it does not close the
shell).

**Reset:** `lab prepare network clean`. To start fully fresh, type `exit`
and run the host command again.

**Check:** Why does the summary say `0% packet loss` here, and what does
`2 packets transmitted, 2 received` prove? Answer: The two packets went
to your own machine (or the stand-in) and both came back, so the path
works. Loss would show as a lower "received" count.

**Covers:** C-Step07-001..C-Step07-006

## Unit U-Step07-trace: Follow the Hops {#u-step07-trace}

**Book:** *Ten Steps to Linux Survival*, [The Whole Wide World](../../Step07.md#the-whole-wide-world)

**Objective:** Print the hops between you and a destination with
`traceroute` and `tracepath`, and tell a number from a name in a hop line.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** Your own machine is zero routers away. How many hops do you
expect `traceroute` to print for `127.0.0.1`?

**Trace:** Covers C-Step07-008, C-Step07-009 and C-Step07-010. The option
`-n` prints numbers only, and `-m 3` allows at most three hops.

*Container Bash:*

```bash
traceroute -n -m 3 127.0.0.1
tracepath -n -m 3 127.0.0.1
```

*Output:*

```text
traceroute to 127.0.0.1 (127.0.0.1), 3 hops max, 60 byte packets
 1  127.0.0.1  0.083 ms  0.054 ms  0.048 ms
 1:  127.0.0.1               0.045ms reached
     Resume: pmtu 65535 hops 1 back 1
```

The times differ on your machine. Spaces in the `tracepath` line are
adjusted here.

**Vary:** Leave out `-n` (C-Step07-012). Also look at the first line of
`traceroute google.com` (C-Step07-007).

*Container Bash:*

```bash
traceroute -m 3 127.0.0.1
traceroute google.com | head -n 2
```

**Expect:** Without `-n` the hop line holds a name:
` 1  localhost (127.0.0.1)  0.012 ms  0.003 ms  0.002 ms`. For
`google.com` the output is these two lines (times differ), because the
lab resolver answers with a stand-in address and that address is hop 1:

*Output:*

```text
traceroute to google.com (127.0.0.2), 30 hops max, 60 byte packets
 1  127.0.0.2 (127.0.0.2)  0.154 ms  0.103 ms  0.095 ms
```

**Diagnose:** If a hop line shows `* * *`, the hop did not answer in time.
Here, hop 1 always answers. If `traceroute: command not found` appears,
you are in the `admin` lab, where that program is removed on purpose; use
the `network` lab for this unit.

**Reset:** Nothing to restore; `cd ~/practice`.

**Check:** What is the difference between the two `traceroute` lines for
`127.0.0.1` with and without `-n`? Answer: With `-n` it prints the
address only; without it, `traceroute` looks the address up and prints
the name `localhost` first.

**Covers:** C-Step07-007..C-Step07-012

## Unit U-Step07-names: Look Up Names {#u-step07-names}

**Book:** *Ten Steps to Linux Survival*, [The Whole Wide World](../../Step07.md#the-whole-wide-world)

**Objective:** Ask the lab's name server a question with `dig`, look up a
name from `/etc/hosts` with `getent`, and read a WHOIS record.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** The lab has no outside network. Which address do you expect
`dig yahoo.com` to return, and which server do you expect to answer?

**Trace:** Covers C-Step07-013 (`dig`), C-Step07-015 and C-Step07-016
(`getent`). Only the first lines of `dig` are shown.

*Container Bash:*

```bash
dig yahoo.com | head -n 22
getent hosts localhost
getent hosts 127.0.0.1
```

*Output:*

```text
; <<>> DiG 9.18.39-0ubuntu0.24.04.9-Ubuntu <<>> yahoo.com
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 40759
...
;; QUESTION SECTION:
;yahoo.com.			IN	A

;; ANSWER SECTION:
yahoo.com.		0	IN	A	127.0.0.2

;; Query time: 0 msec
;; SERVER: 127.0.0.1#53(127.0.0.1) (UDP)
...
127.0.0.1       localhost
127.0.0.1       localhost
```

The `id`, the date and the `dig` version differ for you.

**Vary:** Ask the resolver directly for a short answer (C-Step07-018), and
read a WHOIS record from the lab's stand-in WHOIS server (C-Step07-019).

*Container Bash:*

```bash
dig +short localhost @127.0.0.1
whois yahoo.com | head -n 12
```

**Expect:** The first command prints the single line `127.0.0.1`. The
second prints `Whois Server Version 2.0`, then entries that include
`Server Name: YAHOO.COM.ACCUTAXSERVICES.COM`, with addresses and
registrar names. The record is a fixture shaped like the book's.

*Output:*

```text

Whois Server Version 2.0

Domain names in the .com and .net domains can now be registered
with many different competing registrars. Go to http://www.internic.net
for detailed information.

   Server Name: YAHOO.COM.ACCUTAXSERVICES.COM
   IP Address: 98.136.43.32
   IP Address: 66.196.84.168
   Registrar: WILD WEST DOMAINS, LLC
   Whois Server: whois.wildwestdomains.com
```

**Diagnose:** If `dig` says `command not found`, or it times out, you are
not in the network lab. If `getent hosts localhost` prints only `::1`,
you are probably in a stock container and not in this lab image.

**Reset:** Nothing to restore.

**Check:** Which server answered the `dig` question, and why is that
server on your own machine? Answer: `127.0.0.1#53`: the lab runs its own
small name server, because there is no outside network to ask.

**Covers:** C-Step07-013..C-Step07-019

## Unit U-Step07-sudo: Refused Without sudo {#u-step07-sudo}

**Book:** *Ten Steps to Linux Survival*, [sudo Make Me a Sandwich](../../Step07.md#sudo-make-me-a-sandwich)

**Objective:** See what `apt-get update` does for an ordinary user, then
run it with `sudo` in the lab's root exercise environment.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** Updating the system's package lists changes system files.
Do you expect it to work for an ordinary user? What exit status do you
expect?

**Trace:** Covers C-Step07-020, an intended error.

*Container Bash:*

```bash
apt-get update
echo "status=$?"
```

*Output:*

```text
Reading package lists...
E: Could not open lock file /var/lib/apt/lists/lock - open (13: Permission denied)
E: Unable to lock directory /var/lib/apt/lists/
status=100
```

**Vary:** Leave the practice shell with `exit`. Open the root exercise
environment, where `sudo` works for `learner`, and run the same command
with `sudo` (C-Step07-021). Nothing here touches your own computer: the
environment is a separate disposable container, and it updates from a
small local repository.

*Host shell:*

```bash
bash exercises/linux/env/docker.sh root --as learner network
```

*Container Bash:*

```bash
sudo apt-get update
echo "status=$?"
```

**Expect:** Exit status 0 and lines that name the lab's local repository,
like these (the book shows Linux Mint and Ubuntu servers instead):

*Output:*

```text
Get:1 file:/srv/lab-apt ./ InRelease
Ign:1 file:/srv/lab-apt ./ InRelease
Get:2 file:/srv/lab-apt ./ Release
Ign:2 file:/srv/lab-apt ./ Release
Get:3 file:/srv/lab-apt ./ Packages [312 B]
Reading package lists...
status=0
```

**Diagnose:** If the first command asks for a password or says `command
not found`, you are not in the lab. If `sudo` says `no new privileges`,
you are in the ordinary practice shell: only `docker.sh root` allows
`sudo`. The two `E:` lines of the error are what current `apt` prints; the
book's text from 2015 has four.

**Reset:** Type `exit`. The container, and what you did in it, is removed.

**Check:** Why did the same command work with `sudo` in the second
shell? Answer: `sudo` runs it as the administrator (`root`), who may lock
and change the package lists. In the root environment the lab permits
that.

**Covers:** C-Step07-020..C-Step07-021

## Unit U-Step07-perms: Permission Denied on Purpose {#u-step07-perms}

**Book:** *Ten Steps to Linux Survival*, [sudo Make Me a Sandwich](../../Step07.md#sudo-make-me-a-sandwich)

**Objective:** Read the message `Permission denied`, change a file mode
with `chmod`, and see that the status of a failed command is 1.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network clean
cd ~/practice
```

**Predict:** `/etc/shadow` holds password hashes. What will an ordinary
user get from `cat /etc/shadow`? What will `echo $?` print next?

**Trace:** Covers C-Step07-022 to C-Step07-030. No `sudo` is used.

*Container Bash:*

```bash
cat /etc/shadow
echo $?
echo secret > locked.txt
chmod 000 locked.txt
cat locked.txt
chmod 600 locked.txt
cat locked.txt
```

*Output:*

```text
cat: /etc/shadow: Permission denied
1
cat: locked.txt: Permission denied
secret
```

**Vary:** Repeat the first command and the status on one line
(C-Step07-031).

*Container Bash:*

```bash
cat /etc/shadow; echo $?
```

**Expect:** The error goes to standard error, and the only thing on
standard output is the line `1`.

**Diagnose:** If `cat locked.txt` works after `chmod 000`, you are root;
leave with `exit` and use the ordinary practice shell. If `chmod` says
`No such file`, run `echo secret > locked.txt` again in `~/practice`.

**Reset:** `lab prepare network clean` removes the Try-it files.

**Check:** What does mode `000` take away, and what does `600` give back?
Answer: `000` allows nobody to read, write or run the file; `600` lets
the owner read and write.

**Covers:** C-Step07-022..C-Step07-031

## Unit U-Step07-surf: Browse in the Terminal {#u-step07-surf}

**Book:** *Ten Steps to Linux Survival*, [Surfin' the Command Prompt](../../Step07.md#surfin-the-command-prompt)

**Objective:** Open a page in the text browser `lynx` and quit it with
the keyboard.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** The lab has no internet. What kind of page do you expect
`lynx http://google.com` to show: the real site, or something else?

**Trace:** Covers C-Step07-033 (keys). Type the command, wait for the
page, press `q`, and answer `y` to the question.

*Container Bash:*

```bash
lynx http://google.com
```

*Output:*

```text
(NORMAL LINK) Use right-arrow or <return> to activate.
```

That help line is at the bottom of the screen. The page title is `Google`,
and the page shows the links `Search` and `Images` and a button `Google
Search`. It is a stand-in page that the lab's web server sends, so
the screen differs from the book's.

**Vary:** Quit step by step: press `q`, and then `y` at the question.

*Container Bash:*

```bash
lynx http://google.com
```

**Expect:** `lynx` leaves the screen and you are back at the Bash prompt.
Pressing `q` once is not enough: `lynx` asks before it quits.

**Diagnose:** If the screen looks garbled after you quit, run `reset`. If
`lynx` shows no `Google` page, check that you typed the address with
`http://` and that you started the `network` lab.

**Reset:** `exit`, then start the lab again.

**Check:** Which web server answered, and where does it run? Answer: a
small stand-in server at `127.0.0.2`, inside the lab.

**Covers:** C-Step07-032..C-Step07-034

## Unit U-Step07-pipe: Never Pipe a Stranger's Script {#u-step07-pipe}

**Book:** *Ten Steps to Linux Survival*, [Surfin' the Command Prompt](../../Step07.md#surfin-the-command-prompt)

**Objective:** Read the shape of `curl URL | bash` and `wget -O - URL |
bash`, and run them safely in the lab with a harmless script.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network foocorp-harmless
cd ~/practice
```

**Predict:** A pipe to `bash` runs whatever text arrives. If the file only
prints a line, what do you expect to see on screen?

**Safety first.** The book shows a bad script that contains `rm -rf /*`.
In this guide that script is only ever displayed, never executed. The
piped runs below use the lab's harmless lesson: the file served at
`http://foocorp.com/installs/install.sh` only prints one line. The lab
also refuses to run a pipe to `bash` while the bad text is being served.

**Trace:** Covers C-Step07-035 (`wget`) and C-Step07-036 (`curl`) with the
harmless script. The `wget` progress text goes to standard error.

*Container Bash:*

```bash
wget -O - http://foocorp.com/installs/install.sh | bash
curl http://foocorp.com/installs/install.sh | bash
```

*Output:*

```text
--2026-12-02 14:10:58--  http://foocorp.com/installs/install.sh
Resolving foocorp.com (foocorp.com)... 127.0.0.3
Connecting to foocorp.com (foocorp.com)|127.0.0.3|:80... connected.
HTTP request sent, awaiting response... 200 OK
...
bad guy: this line could have deleted your files
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
...
bad guy: this line could have deleted your files
```

The date, the speeds and the byte counts differ for you. The progress
table of `curl` can be missing on a terminal.

**Vary:** The safe habit is to save the file, read it, and only then
decide. Save and display the script, which is still the harmless one
(C-Step07-037 and C-Step07-038 show the same steps with the book's bad
script: they only fetch and display it).

*Container Bash:*

```bash
curl -s http://foocorp.com/installs/install.sh > install.sh
cat install.sh
```

**Expect:** `cat` prints three lines of script text and runs nothing:
a `#!/bin/bash` line, a comment, and an `echo` line. Reading is safe;
running is the risky step.

**Diagnose:** If `curl` prints `Could not resolve host`, you are not in
the network lab. If you see a script that contains `rm -rf`, someone
changed the lesson: do not run it. Use `lab prepare network
foocorp-harmless` to restore the harmless one.

**Reset:** `lab prepare network foocorp-harmless`, then `rm -f
~/practice/install.sh`.

**Check:** Which of the two steps is the dangerous one in `curl URL |
bash`: fetching, or piping to `bash`? Answer: piping to `bash`. Fetching
only copies text; `bash` runs it.

**Covers:** C-Step07-035..C-Step07-038

## Unit U-Step07-file: Save, Read, Then Run {#u-step07-file}

**Book:** *Ten Steps to Linux Survival*, [Surfin' the Command Prompt](../../Step07.md#surfin-the-command-prompt)

**Objective:** Fetch a script into a file, read it, set the execute mode
and run it only after you read it. Practice the pipe with a local file
instead of a network.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network foocorp-good-script
cd ~/practice
```

**Predict:** The good-guy script holds only comments. What do you expect
`./install.sh` to print, and what status?

**Trace:** Covers C-Step07-039 to C-Step07-042 (the good-guy script).

*Container Bash:*

```bash
curl http://foocorp.com/installs/install.sh > install.sh
cat install.sh
chmod 770 install.sh
./install.sh
echo "status=$?"
```

*Output:*

```text
#!/bin/bash
# I'm a script from a good guy.
# Do some stuff...
status=0
```

Nothing prints between the script text and `status=0`: the script holds
only comments. A `curl` progress table can appear before the script text.

**Vary:** Practice the pipe without any network. The next commands build
a file named `install.sh` in a local folder, and `curl` reads it with a
`file://` address (C-Step07-043 to C-Step07-051). The text of the file
is the "bad guy" comment plus an `echo`; the script does not delete
anything.

*Container Bash:*

```bash
mkdir -p foocorp
printf '%s\n' '#!/bin/bash' "# I'm a script from a bad guy, check out the next line!" 'echo "bad guy: this line could have deleted your files"' > foocorp/install.sh
curl -s file://$PWD/foocorp/install.sh > install.sh
cat install.sh
curl -s file://$PWD/foocorp/install.sh | bash
```

**Expect:** `cat` shows the three lines and runs nothing. The pipe
prints the single line `bad guy: this line could have deleted your files`.

*Output:*

```text
#!/bin/bash
# I'm a script from a bad guy, check out the next line!
echo "bad guy: this line could have deleted your files"
bad guy: this line could have deleted your files
```

**Diagnose:** If `curl` prints nothing for a `file://` address, check
that the file exists with `ls foocorp/install.sh`. The address is
`file://` followed by an absolute path, which starts with `/`.

**Reset:** `rm -rf ~/practice/foocorp ~/practice/install.sh`, or `lab
prepare network clean`.

**Check:** After `chmod 770 install.sh`, what does the mode `770` let the
owner do? Answer: read, write and run the script (the `7` in the owner
place).

**Covers:** C-Step07-039..C-Step07-051

## Unit U-Step07-share: Copy Files to and from a Windows Share {#u-step07-share}

**Book:** *Ten Steps to Linux Survival*, [It's Nice to Share](../../Step07.md#its-nice-to-share)

**Objective:** Download files from a share with `smbclient` and `mget`,
and send files back with `mput`.

**Lab:** Directory: `~/practice/winbox-downloads`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network smb-download
cd ~/practice/winbox-downloads
```

**Predict:** The share has three files in `configs`: two end in
`.config`. Which files will `mget *.config` copy?

**Trace:** Covers C-Step07-052. The share `//winbox/myshare` is a real
Samba server inside the lab. The account and password are lab values.

*Container Bash:*

```bash
smbclient //winbox/myshare -U myuser%mypassword -W mywindomain -c "prompt;cd configs;mget *.config;exit"
ls
```

*Output:*

```text
getting file \configs\web.config of size 52 as web.config (25.4 KiloBytes/sec) (average 25.4 KiloBytes/sec)
getting file \configs\app.config of size 53 as app.config (51.8 KiloBytes/sec) (average 34.2 KiloBytes/sec)
app.config
web.config
```

The `getting file` lines are printed on standard error. Speeds differ for you.

**Vary:** Send the two files back with `mput` (C-Step07-053).

*Container Bash:*

```bash
smbclient //winbox/myshare -U myuser%mypassword -W mywindomain -c "prompt;mput *.config;exit"
```

**Expect:** Exit status 0 and `putting file` lines:

*Output:*

```text
putting file app.config as \app.config (51.8 kb/s) (average 51.8 kb/s)
putting file web.config as \web.config (50.8 kb/s) (average 51.3 kb/s)
```

**Diagnose:** If `smbclient` reports a logon error, check the account
`myuser%mypassword`. If it cannot connect, you are not in the network lab.

**Reset:** `lab prepare network smb-download` empties the folder.

**Check:** Why is the file `readme.txt` not in your folder? Answer: the
pattern `*.config` matches only names that end with `.config`.

**Covers:** C-Step07-052..C-Step07-053

## Unit U-Step07-mail: Send Mail from the Command Line {#u-step07-mail}

**Book:** *Ten Steps to Linux Survival*, [You've Got Mail](../../Step07.md#youve-got-mail)

**Objective:** Send a message with an attachment using `email` and find
the message in the lab's local mail sink.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network email
cd ~/practice
```

**Predict:** The mail server in the lab is a sink. Do you expect the
message to be delivered to a real address, or to stay in the lab?

**Trace:** Covers C-Step07-054. The name `smtp` is the lab's sink server.

*Container Bash:*

```bash
email --blank-mail --subject "Possibly corrupted files found..." --smtp-server smtp --attach badfiles.csv --from-name NoReply --from-addr noreply@mycorp.com alert@mycorp.com
echo "status=$?"
ls /var/spool/lab-smtp
head -n 8 /var/spool/lab-smtp/0001.eml
cat /var/spool/lab-smtp/0001.env
```

*Output:*

```text
status=0
0001.eml
0001.env
Subject: Possibly corrupted files found...
From: "NoReply" <noreply@mycorp.com>
To: <alert@mycorp.com>
Date: Wed, 02 Dec 2026 14:02:39 +0000
Mime-Version: 1.0
Content-Type: multipart/mixed; boundary="=-ierWrJ0GdJhSh4R"
X-Mailer: Cleancode.email v3.2.3-git
mail_from=noreply@mycorp.com
rcpt_to=alert@mycorp.com
```

The date and the `boundary` text differ for you.

**Vary:** Read the whole message file and find the attachment name.

*Container Bash:*

```bash
grep -i 'filename' /var/spool/lab-smtp/0001.eml
```

**Expect:** One line that names `badfiles.csv`, the attachment. If the
message file holds the attachment, the `email` program did attach it.

**Diagnose:** If `email: command not found`, you are not in the network
lab. If the status is not 0, check that `badfiles.csv` exists with `ls`:
the lesson `email` creates it.

**Reset:** `lab prepare network email`.

**Check:** Where did your message go? Answer: into the file
`/var/spool/lab-smtp/0001.eml` of the lab's sink; nothing left the lab.

**Covers:** C-Step07-054

## Unit U-Step07-telnet: Speak HTTP and SMTP by Hand {#u-step07-telnet}

**Book:** *Ten Steps to Linux Survival*, [Let's Connect](../../Step07.md#lets-connect)

**Objective:** Use `telnet` to open a TCP port, type an HTTP request
and an SMTP conversation by hand, and leave with the escape key.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** A web server answers a plain-text request. Which status
line do you expect for `GET / HTTP/1.1` on the lab's `google.com`?

**Trace:** Covers C-Step07-055 (keys). Type the command, then the
request line, then press Enter twice. When the page ends, press
Ctrl-] and type `quit`.

*Container Bash:*

```bash
telnet google.com 80
```

*Output:*

```text
Trying 127.0.0.2...
Connected to google.com.
Escape character is '^]'.
GET / HTTP/1.1

HTTP/1.1 200 OK
Server: labweb/1.0 Python/3.12.3
Date: Wed, 02 Dec 2026 14:03:02 GMT
Content-Type: text/html
Content-Length: 653
...
<html><head><title>Google</title></head><body>
...
</body></html>
^]
telnet> quit
Connection closed.
```

The lines `GET / HTTP/1.1` and the blank line are what you type. The date
and the `Content-Length` can differ for you.

**Vary:** Talk to the lab's mail server on port 25 (C-Step07-056). Type
each line and press Enter after it.

*Container Bash:*

```bash
telnet smtp 25
```

Then type these lines into the `telnet` session (they are not Bash
commands), one at a time:

*Container Bash:*

```text
HELO myhost
MAIL FROM:<myuser@mydomain.com>
RCPT TO:<youruser@yourdomain.com>
DATA
This is an email. A single period terminates it.
.
QUIT
```

**Expect:** The server answers each step with a numbered line.

*Output:*

```text
Trying 127.0.0.5...
Connected to smtp.
Escape character is '^]'.
220 smtp.lab Python SMTP 1.4.4.post2
HELO myhost
250 smtp.lab
MAIL FROM:<myuser@mydomain.com>
250 OK
RCPT TO:<youruser@yourdomain.com>
250 OK
DATA
354 End data with <CR><LF>.<CR><LF>
This is an email. A single period terminates it.
.
250 OK message queued in the lab sink
QUIT
221 Bye
Connection closed by foreign host.
```

**Diagnose:** If `telnet` cannot connect, you are not in the network lab. If the web page never comes, you may have pressed Enter only once:
the request needs the blank line. If you cannot leave, press Ctrl-] and
type `quit`.

**Reset:** `exit` and start the lab again. The mail sink keeps the last
message, which is harmless.

**Check:** Which number begins each "everything is fine" reply in SMTP
here? Answer: 250 for the steps, 354 asks for the message text, and 221
says goodbye.

**Covers:** C-Step07-055..C-Step07-056

## Unit U-Step07-http: A Server and a Hand-Typed Request {#u-step07-http}

**Book:** *Ten Steps to Linux Survival*, [Let's Connect](../../Step07.md#lets-connect)

**Objective:** Start a small web server, send a request through a Bash
network file descriptor, read an HTTP 200 and an HTTP 404, and stop the
server.

**Lab:** Directory: `~/practice/www`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network clean
cd ~/practice
```

**Predict:** You ask for a file that exists, and then for one that does
not. Which numeric code does each reply carry?

**Trace:** Covers C-Step07-057 to C-Step07-066 (the 200). The server is
a one-line Python program that listens only on your own machine.

*Container Bash:*

```bash
mkdir -p www && echo "hello from loopback" > www/hello.txt && cd www
python3 -m http.server 8080 --bind 127.0.0.1 > /dev/null 2>&1 &
server=$!
sleep 1
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /hello.txt HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n' >&3
cat <&3
exec 3>&-
```

*Output:*

```text
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.12.3
Date: Wed, 02 Dec 2026 13:59:57 GMT
Content-type: text/plain
Content-Length: 20
Last-Modified: Wed, 02 Dec 2026 13:59:56 GMT

hello from loopback
```

Each header line ends with an invisible carriage return. The dates differ
for you.

**Vary:** Ask for a file that does not exist (C-Step07-067), then stop the
server (C-Step07-068).

*Container Bash:*

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /nothing.txt HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n' >&3
cat <&3
exec 3>&-
kill "$server"
```

**Expect:** The first line of the reply is `HTTP/1.0 404 File not
found`. `cat` itself exits with status 0, because an HTTP error is a
successful network exchange. After `kill`, nothing listens on port 8080.

**Diagnose:** If `exec 3<>/dev/tcp/...` says `Connection refused`, the
server has not started yet: wait a second and try again. If `Address
already in use` appears when you start the server, an earlier server
still runs: stop it with `kill "$server"`, or leave and restart the lab.

**Reset:** `kill "$server" 2>/dev/null; exec 3>&-; lab prepare network clean`

**Check:** Which code means "found" and which means "not found"? Answer:
200 for found, 404 for not found.

**Covers:** C-Step07-057..C-Step07-068

## Unit U-Step07-smtp: Write and Test a Fake Mail Server {#u-step07-smtp}

**Book:** *Ten Steps to Linux Survival*, [Let's Connect](../../Step07.md#lets-connect)

**Objective:** Save the chapter's 30-line Python program as a fake SMTP
server, start it, and talk to it with a Bash file descriptor.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network clean
cd ~/practice
```

**Predict:** The program prints `220` when you connect. How many replies
do you expect for the seven lines you send?

**Trace:** Covers C-Step07-069 to C-Step07-078. First save the program:
copy the 30 lines of the chapter's SMTP Try-it box, which begin with
`cat > fakesmtp.py <<'EOF'` and end at the line `EOF`, and paste them at
the prompt (C-Step07-070). Then run:

*Container Bash:*

```bash
python3 fakesmtp.py 2525 > /dev/null 2>&1 &
server=$!
sleep 1
exec 3<>/dev/tcp/127.0.0.1/2525
printf 'HELO myhost\r\nMAIL FROM:<me@example.test>\r\nRCPT TO:<you@example.test>\r\nDATA\r\nThis is an email.\r\n.\r\nQUIT\r\n' >&3
cat <&3
exec 3>&-
```

*Output:*

```text
220 localhost fake SMTP ready
250 OK
250 OK
250 OK
354 End data with <CR><LF>.<CR><LF>
250 Queued
221 Bye
```

**Vary:** Connect again and send `HELO` with no host name (C-Step07-079),
then stop the server (C-Step07-080).

*Container Bash:*

```bash
exec 3<>/dev/tcp/127.0.0.1/2525; printf 'HELO\r\nQUIT\r\n' >&3; cat <&3; exec 3>&-
kill "$server"
```

**Expect:** Three lines: the greeting, an error, and goodbye.

*Output:*

```text
220 localhost fake SMTP ready
501 HELO needs a host name
221 Bye
```

**Diagnose:** If `fakesmtp.py` is missing, the paste did not work: check
with `ls fakesmtp.py` and `wc -l fakesmtp.py` (30 lines). If the port is
busy, stop the old server with `kill "$server"`.

**Reset:** `kill "$server" 2>/dev/null; exec 3>&-; lab prepare network clean`

**Check:** Which reply code shows a refused command? Answer: `501`, a
syntax error in the command you sent.

**Covers:** C-Step07-069..C-Step07-080

## Unit U-Step07-ssh: Log In to Another Machine {#u-step07-ssh}

**Book:** *Ten Steps to Linux Survival*, [Let's Connect](../../Step07.md#lets-connect)

**Objective:** Log in to the lab's second machine with `ssh`, see who and
where you are, copy files with `scp`, and answer the first-connection
question.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network scp
cd ~/practice
```

**Predict:** After `ssh myuser@remoteserver`, will `whoami` print your
local name, or `myuser`? Will `pwd` print a path on your machine?

**Trace:** Covers C-Step07-081 and C-Step07-082. The peer is another
container (`remotehost`); the lesson installed the lab key, so there is
no question and no password. After the login, type the three commands
and then `exit`.

*Container Bash:*

```bash
ssh myuser@remoteserver
```

*Output:*

```text
myuser@remotehost:~$ whoami
myuser
myuser@remotehost:~$ pwd
/home/myuser
myuser@remotehost:~$ exit
logout
Connection to remoteserver closed.
```

Now the copy from your machine to the peer, and a check there:

*Container Bash:*

```bash
ls -R myfiles
scp -r myfiles/* myuser@remoteserver:/home/myuser/.
ssh myuser@remoteserver ls -R /home/myuser
```

*Output:*

```text
myfiles:
a.txt
sub

myfiles/sub:
b.txt
/home/myuser:
a.txt
sub

/home/myuser/sub:
b.txt
```

**Vary:** See the first-connection question and the password path
(C-Step07-083, C-Step07-084). Prepare the lesson that forgets the key, then log in to
`remotehost`.

*Container Bash:*

```bash
lab prepare network ssh-first-connection
ssh myuser@remotehost
```

**Expect:** `ssh` asks whether to trust the host. Type `yes`, then the
password `mypassword` (it is not shown while you type). At the remote
prompt, type `exit`.

*Output:*

```text
The authenticity of host 'remotehost (172.19.0.2)' can't be established.
ED25519 key fingerprint is SHA256:ocq8JhxH2ih0QOlwmbVHtzOvcPggTWKNxsE6ZLNlGhE.
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
Warning: Permanently added 'remotehost' (ED25519) to the list of known hosts.
myuser@remotehost's password:
myuser@remotehost:~$ exit
logout
Connection to remotehost closed.
```

The address and the fingerprint differ at every start: the peer makes a
new host key each time. The password is a public lab value that opens
only this disposable peer.

**Diagnose:** If `ssh` asks for the password again, check that you typed
`mypassword` exactly. To get the first-connection question again, run
`lab prepare network forget-hosts`. If you see the `(yes/no/[fingerprint])` text where the book shows `(yes/no)`,
that is newer OpenSSH, and the question is the same.

**Reset:** `lab prepare network forget-hosts` (forgets the saved host
keys) or `lab prepare network ssh-keys` (login with no question).

**Check:** What does `hostname` print at the remote prompt, and what does
that prove? Answer: `remotehost`; the commands ran on the second
container and not on your own.

**Covers:** C-Step07-081..C-Step07-084

## Unit U-Step07-rsync: Copy and Mirror with rsync {#u-step07-rsync}

**Book:** *Ten Steps to Linux Survival*, [Let's Connect](../../Step07.md#lets-connect)

**Objective:** Preview a copy with `--dry-run`, copy a folder tree, see
how `--delete` removes extra files, and push a site to the SSH peer.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
lab prepare network clean
cd ~/practice
```

**Predict:** `rsync --dry-run` only describes what it would do. After a
dry run, will `staging` still be empty?

**Trace:** Covers C-Step07-087 to C-Step07-096.

*Container Bash:*

```bash
mkdir -p website/css staging
echo "<h1>home</h1>" > website/index.html
echo "body {}" > website/css/site.css
rsync --dry-run --recursive --verbose website/ staging
ls staging
rsync --recursive website/ staging
diff -r website staging && echo "directories match"
```

*Output:*

```text
sending incremental file list
index.html
css/
css/site.css

sent 133 bytes  received 26 bytes  318.00 bytes/sec
total size is 22  speedup is 0.14 (DRY RUN)
directories match
```

`ls staging` printed nothing. The byte counts differ for you.

**Vary:** Put a stray file in `staging` and see what `--delete` does,
first as a dry run and then for real (C-Step07-097, C-Step07-098). Then
copy without the trailing slash (C-Step07-099).

*Container Bash:*

```bash
echo stray > staging/extra.txt
rsync --dry-run --recursive --verbose --delete website/ staging
rsync --recursive --verbose --delete website/ staging
rsync --recursive website staging
ls staging
```

**Expect:** Both of the first two runs print `deleting extra.txt`; only
the dry run ends with `(DRY RUN)` and leaves the file. The last copy
makes `staging/website` because there is no slash after `website`.

*Output:*

```text
sending incremental file list
deleting extra.txt
index.html
css/site.css

sent 126 bytes  received 32 bytes  316.00 bytes/sec
total size is 22  speedup is 0.14 (DRY RUN)
sending incremental file list
deleting extra.txt
index.html
css/site.css

sent 232 bytes  received 68 bytes  600.00 bytes/sec
total size is 22  speedup is 0.07
css
index.html
website
```

**Now to a second machine.** Use the lesson that prepares `~/dev/website`
and a `public_html` folder on the peer (C-Step07-085). The same options
as the book, plus `--exclude`, send the site and delete `extra.txt` there:

*Container Bash:*

```bash
lab prepare network rsync-remote
rsync --delete --progress --recursive --verbose --exclude '.git' --exclude '.bak' ~/dev/website/ myuser@mysite.com:public_html
ssh myuser@mysite.com 'cd public_html && find . -type f | sort'
```

*Output:*

```text
sending incremental file list
deleting extra.txt
index.html
...
css/
css/site.css
...
sent 259 bytes  received 77 bytes  224.00 bytes/sec
total size is 22  speedup is 0.07
./css/site.css
./index.html
```

Lines of progress (`100%` with a rate) are trimmed here. For the local
form with the same options, use `lab prepare network rsync-local` and
the destination `/var/nginx/staging/website` (C-Step07-086).

**Diagnose:** If `rsync` says `command not found` on the peer, you are
not using the lab's peer. If it asks for a password, run `lab prepare
network rsync-remote` again: the lesson sets up the key. If you see `no
such file` for `~/dev/website`, run the lesson first.

**Reset:** `rm -rf ~/practice/website ~/practice/staging`, and `lab
prepare network rsync-remote` for the remote part.

**Check:** What is the difference between `website/` and `website` as the
source? Answer: With the slash, rsync copies the contents into the
target. Without it, it copies the folder itself, so you get
`staging/website`.

**Covers:** C-Step07-085..C-Step07-099

## Unit U-Step07-config: Read Your Network Settings {#u-step07-config}

**Book:** *Ten Steps to Linux Survival*, [Network Configuration](../../Step07.md#network-configuration)

**Objective:** Read the loopback interface with `ifconfig` and `ip`, and
read the name server and host files.

**Lab:** Directory: `~/practice`

*Host shell:*

```bash
bash exercises/linux/env/docker.sh shell network
```

*Container Bash:*

```bash
cd ~/practice
```

**Predict:** Every Linux machine has a loopback interface named `lo`.
Which address do you expect it to have?

**Trace:** Covers C-Step07-100 to C-Step07-107.

*Container Bash:*

```bash
ip addr show lo
cat /etc/resolv.conf
cat /etc/hosts
ifconfig lo
```

*Output:*

```text
1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default qlen 1000
    link/loopback 00:00:00:00:00:00 brd 00:00:00:00:00:00
    inet 127.0.0.1/8 scope host lo
       valid_lft forever preferred_lft forever
    inet6 ::1/128 scope host
       valid_lft forever preferred_lft forever
nameserver 127.0.0.1
search lan
options ndots:0
127.0.0.1	localhost
::1	ip6-localhost ip6-loopback
...
172.18.0.3	lab
lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
        inet6 ::1  prefixlen 128  scopeid 0x10<host>
        loop  txqueuelen 1000  (Local Loopback)
...
```

The packet counts that `ifconfig` prints under these lines, and the
172.x address, differ for you.

**Vary:** List all interfaces (C-Step07-108) and use the full `ifconfig`
(C-Step07-100, C-Step07-109).

*Container Bash:*

```bash
ip addr
ifconfig
```

**Expect:** `ip addr` lists `lo` with `inet 127.0.0.1/8` and at least one
other interface with its own address. `ifconfig` prints the same two
facts in the older style.

**Diagnose:** If `ifconfig: command not found`, you are not in the lab
image. If `/etc/resolv.conf` shows another name server, that is fine: the
lab's own shows `nameserver 127.0.0.1`.

**Reset:** Nothing to restore.

**Check:** Which file maps a name to an address without asking a server?
Answer: `/etc/hosts`.

**Covers:** C-Step07-100..C-Step07-109
