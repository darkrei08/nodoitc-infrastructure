# 13 — Firewall and sysctl: targeted configuration

## Do not apply the broad UFW block

The example with ufw reset and dozens of ports is not a safe baseline. Reset removes existing rules; opening databases, mail, DNS and SSH to everyone increases exposure. Rules without a protocol may open both TCP and UDP. Do not use the same policy for PVE, VPS and guests.

## 1. Inventory

On an authorized Debian guest:

~~~bash
sudo ufw status verbose
sudo ufw status numbered
sudo ss -lntup
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
~~~

Compare services, interfaces and authorized sources with provider rules. Do not paste sensitive output. For Proxmox assess PVE firewall at datacenter, node and guest levels; do not layer UFW without a plan.

## 2. Example rules

Keep recovery console and session open. Verify the actual SSH port and administrative subnet first. Dry-run does not apply rules:

~~~bash
read -rp "Authorized admin subnet: " ADMIN_CIDR
read -rp "Actual SSH TCP port: " SSH_PORT
sudo ufw --dry-run allow from "$ADMIN_CIDR" to any port "$SSH_PORT" proto tcp
~~~

Only after approval apply the rule without --dry-run. Verify a second session before setting default deny incoming or enabling UFW. Check actual reachability externally. Do not use reset routinely.

Docker can publish ports through NAT rules that bypass ordinary UFW rules. Prefer binding to a private IP, provider firewall and rules compatible with the Docker backend; verify externally. Do not blindly modify Docker or Tailscale chains.

## 3. Sysctl

The supplied sysctl files are comparison material, not ready-made profiles. Do not copy sysctl-opt.conf or sysctl.conf.vps.conf wholesale. Forwarding is for routers; strict rp_filter can break asymmetric routing or VPNs; TCP buffers, swappiness and BBR depend on workload and kernel.

~~~bash
sysctl net.ipv4.conf.all.rp_filter
sysctl net.ipv4.tcp_congestion_control
sysctl net.ipv4.tcp_available_congestion_control
~~~

Measure before changing. For a router use a dedicated /etc/sysctl.d/ file only for approved parameters, record previous values and verify recovery. See [Tailscale](09-tailscale.md). Do not blindly run sysctl --system on PVE or VPS: it loads other configurations too.

## 4. SSH and Fail2Ban

Follow [SSH](10-ssh.md) before changing ports or disabling passwords. Fail2Ban is optional, not a substitute for keys and private access. If used, match the port and backend to actual logs, then check fail2ban-client status sshd. Debian may log to journald rather than /var/log/auth.log.

Sources: [Docker and UFW](https://docs.docker.com/engine/network/packet-filtering-firewalls/), [Linux sysctl](https://docs.kernel.org/networking/ip-sysctl.html), [UFW](https://documentation.ubuntu.com/server/how-to/security/firewalls/).

---
