# 16 — SSH keys and hardening step by step

## 1. Create the key on the controller, not the server

Run in WSL Debian on the PC. First check whether the name exists:

~~~bash
ls -l ~/.ssh
~~~

If files exist, choose a new name. Otherwise:

~~~bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/nodoitc-alice -C alice-nodoitc
~~~

Enter a strong passphrase at the prompt. `nodoitc-alice` is private: never copy it to the server or Git. `nodoitc-alice.pub` is public.

A message such as `Your public key has been saved in .../nodoitc-alice.pub` confirms creation. Never share the file without the extension.

## 2. Verify the server and copy only the public key

From the authorized server console read the fingerprint:

~~~bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
~~~

On the controller replace 192.0.2.10 with the real IP (this is a documentation address). At first connection compare the fingerprint with the console; stop if different. An authorized initial login method is required:

~~~bash
ssh-copy-id -i ~/.ssh/nodoitc-alice.pub alice@192.0.2.10
ssh -o IdentitiesOnly=yes -o PreferredAuthentications=publickey -i ~/.ssh/nodoitc-alice alice@192.0.2.10
~~~

On success you may see a server prompt such as `alice@...:~$`. A local key passphrase prompt is normal; `Permission denied (publickey)` means the key was not accepted.

If initial login is unavailable, use the console: create `/home/alice/.ssh` owned by alice with mode 700, append only the .pub line to authorized_keys, owned by alice with mode 600. Do not overwrite existing keys.

## 3. Manage keys

Start with OpenSSH, a passphrase and ssh-agent in WSL. Load the key for this session:

~~~bash
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/nodoitc-alice
ssh-add -l
~~~

Bitwarden Desktop can store SSH keys and provide an agent; verify Windows/WSL client compatibility before migration. A Windows agent is not automatically available in WSL. Use separate protected keys with minimal permissions for automation. Keep an encrypted recovery backup.

## 4. Harden the server

First verify key login in a second session and keep the console open. **Do not blindly disable root on a Proxmox cluster host**: cluster management may require it. For a Debian guest, after verifying administrative access and recovery, create a file from the root console:

~~~bash
nano /etc/ssh/sshd_config.d/90-nodoitc-hardening.conf
~~~

Candidate content for the guest:

~~~text
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
~~~

Check syntax and effective configuration before reloading:

~~~bash
sshd -t
sshd -T | grep -E '^(pubkeyauthentication|passwordauthentication|kbdinteractiveauthentication|permitrootlogin) '
~~~

If values differ, inspect Include and Match: ordering matters. Only after a correct result:

~~~bash
systemctl reload ssh
~~~

Open a new key session. If it fails, restore the file from the still-open console and validate before reloading. Do not change the port or firewall at the same time.

Sources: [OpenSSH](https://www.openssh.org/manual.html), [Bitwarden SSH agent](https://bitwarden.com/help/ssh-agent/).

---
