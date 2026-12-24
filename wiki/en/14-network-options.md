# 14 — Advanced networking: avoid overlapping roles

## Proxmox material map

| Starting material | Recommended use |
|---|---|
| Initial Proxmox guide | Inventory bridges, storage and backups; do not replace live networking. |
| Harmonized Tailscale guide | [Subnet, DNS, exit and relay](09-tailscale.md) with separate approval. |
| ProtonVPN gateway / Windows-Linux client | Optional egress, not a LAN requirement. |
| Cloudflare Tunnel / Traefik | Selective publication, distinct from DNS-01. |
| Cert / Serve / Funnel | Certificates, private serving and Internet publication are different functions. |
| DERP | Transport relay; not a peer relay or exit node. |
| Sysctl | [Assess by role](13-firewall-sysctl.md), do not copy wholesale. |

## Cloudflare and Tailscale

For a private service prefer Tailscale plus DNS and TLS. Tailscale Serve exposes to authorized tailnet users; Funnel makes the service public. Cloudflare Tunnel can publish an origin without inbound ports, but needs an explicit access policy. DNS-01 with a Cloudflare token for certificates does not require a tunnel. Limit the token to the zone and necessary DNS permissions.

Before publishing: identify hostname, origin and users; configure authentication, TLS and logs; verify from an authorized external network that only the intended service is reachable. Do not publish PVE panels, Docker or registries for convenience.

## ProtonVPN and exit nodes

A Tailscale exit node routes Internet traffic; adding ProtonVPN introduces a second routing and DNS policy. Design routes, IPv6, DNS, failure behavior and isolation first. Do not apply NAT rules or change default routes on a management host without console access and rollback. Verify the network and provider permit the use. Reaching Zot on the LAN normally only needs a subnet route.

## DERP and peer relay

Use Tailscale's managed DERP relays first. A dedicated peer relay needs grants and reachable UDP; self-hosted DERP instead needs a domain, TLS, maintenance and separate design. Do not copy installation scripts or open ports without assessment. See [Tailscale](09-tailscale.md).

Sources: [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve), [Funnel](https://tailscale.com/docs/features/tailscale-funnel), [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/), [DERP](https://tailscale.com/docs/reference/derp-servers).

---
