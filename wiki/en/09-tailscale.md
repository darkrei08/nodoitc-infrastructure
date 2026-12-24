# 09 — Tailscale: DNS, subnet, exit and relay

## Choose the function

| Goal | Function |
|---|---|
| Reach nodes by name | MagicDNS for tailnet devices |
| Reach a LAN IP without a client | Subnet router with approved route |
| Resolve existing LAN names | Split DNS to a reachable LAN resolver |
| Route Internet traffic through a node | Exit node, approved and selected by client |
| Improve non-direct connections | Peer relay, otherwise DERP |

MagicDNS is not LAN multicast discovery: mDNS and broadcast normally do not cross the tailnet. Use managed unicast DNS and specific routes for LAN services; do not expose the entire LAN for convenience.

## 1. Verify from the client

~~~bash
tailscale status
tailscale ip -4
read -rp "Tailnet node name: " NODE
tailscale ping "$NODE"
getent hosts "$NODE"
~~~

Enable MagicDNS in the tailnet DNS console. Verify the full name if the short name is ambiguous. For a name such as registry.home.example configure split DNS for the LAN domain to a resolver holding that record; both resolver and service must be reachable through routes and grants.

## 2. Dedicated router on Proxmox

Use a small VM or dedicated unprivileged LXC. For LXC, in Proxmox GUI → Resources → Add → Device Passthrough add /dev/net/tun; stopping and starting the container requires a maintenance window. Do not make it privileged. Install Tailscale inside the guest using the official guide.

On the Linux router, after verifying firewall and authorization, enable persistent forwarding according to the official guide. Enter only the required subnet:

First inspect existing configuration:

~~~bash
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
~~~

If needed, use sudoedit to create /etc/sysctl.d/99-nodoitc-forward.conf with the following content (the second line is for IPv6). First verify the firewall denies unauthorized forwarding:

~~~text
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
~~~

Apply only after review:

~~~bash
sudo sysctl -p /etc/sysctl.d/99-nodoitc-forward.conf
~~~

The following command replaces advertised routes: include any other approved routes in the list.

~~~bash
read -rp "Authorized LAN CIDR: " LAN_CIDR
sudo tailscale set --advertise-routes="$LAN_CIDR"
~~~

Approve the route in Machines → Subnets and restrict access with grants. On a Linux client that needs the route:

~~~bash
sudo tailscale set --accept-routes=true
~~~

Verify an authorized service port. The router normally uses SNAT: the LAN service may see the router IP. For high availability design redundant routers and test failover.

## 3. Optional exit node

It is not needed to reach Zot. On a dedicated node with forwarding and firewall verified:

~~~bash
sudo tailscale set --advertise-exit-node
~~~

Approve in the console and allow use in policy. On the authorized client:

~~~bash
read -rp "Exit node Tailscale IP: " EXIT_IP
sudo tailscale set --exit-node="$EXIT_IP"
# Return to the normal connection:
sudo tailscale set --exit-node=
~~~

Local LAN access while using an exit node is disabled by default; enable only if needed and assessed. An exit node is not a subnet router substitute.

## 4. Optional peer relay

Measure with tailscale ping and status first. A relay needs a supported version (at least 1.86), reachable UDP and a grant with the tailscale.com/cap/relay capability. policies/peer-relay.example.hujson is an example to merge, not a replacement policy. The relays.yml playbook sets a port on enrolled nodes; it does not configure grants or firewalls.

Sources: [MagicDNS](https://tailscale.com/docs/features/magicdns), [subnet](https://tailscale.com/docs/features/subnet-routers), [exit](https://tailscale.com/docs/features/exit-nodes/configure), [relay](https://tailscale.com/docs/features/peer-relay), [LXC](https://tailscale.com/docs/features/containers/lxc/lxc-unprivileged).

---
