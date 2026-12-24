# 07 — Architecture and boundaries

## Initial decision

Separate management, transport and services. Keep Proxmox as the hypervisor; do not install Docker or Zot directly on the PVE host. Prefer a dedicated VM for untrusted Docker workloads or workloads requiring privileges. An unprivileged LXC is lightweight but shares the host kernel. Do not enable nesting or devices without a need.

| Component | Suggested location | Responsibility |
|---|---|---|
| Proxmox | Physical host | VMs, LXCs, storage and backups |
| Tailscale | Controller and nodes; dedicated router if needed | Private networking, approved routes |
| Existing Zot | Leave in place until inventoried | OCI images, TLS, authentication |
| New Docker | Dedicated VM; LXC only after assessment | Containerized services |
| VPS | Separate nodes | Ansible and workloads by role |

A subnet router is not an exit node. A peer relay is not an application proxy. None is required when clients can connect directly.

## Before changes

1. Record VLANs/CIDRs, DNS, management addresses, CTID/VMID, storage and service owners outside Git.
2. Identify registry consumers and data location. Verify a restore before migration.
3. Draw required flows: controller → SSH; clients → registry HTTPS; router → authorized LAN.
4. Make one change at a time with a recovery console available.

Proxmox and TrueNAS are outside the current automatic playbooks. The following commands are manual procedures, not a verified deployment.

Sources: [Proxmox VE](https://pve.proxmox.com/pve-docs/), [Tailscale subnet routers](https://tailscale.com/docs/features/subnet-routers).

---
