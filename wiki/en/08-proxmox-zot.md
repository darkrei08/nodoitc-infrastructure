# 08 — Proxmox and existing Zot

## 1. Inventory without changes

From the authorized Proxmox console:

~~~bash
pveversion
pct list
qm list
pvesm status
~~~

Select the actual CTID from the list, then inspect configuration locally (it may contain sensitive data):

~~~bash
read -rp "Existing CTID: " CTID
pct config "$CTID"
~~~

Open the container console in the GUI. Identify the service, port, volume and startup method. If it uses Docker:

~~~bash
sudo docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
~~~

Do not publish inspect output, environment variables or configuration files. For systemd, identify the actual unit locally; do not assume Docker.

## 2. Connect without reinstalling

Keep existing images, volumes, credentials and TLS. On an authorized client enter the real registry DNS name:

~~~bash
read -rp "Registry HTTPS hostname: " REGISTRY
getent hosts "$REGISTRY"
curl --silent --show-error --output /dev/null --write-out '%{http_code}\n' "https://$REGISTRY/v2/"
~~~

HTTP 200 or 401 indicates a service response; 401 requires authentication. Verify certificate hostname and trust. For a private CA use the approved bundle with --cacert, never --insecure.

Configure a client credential helper first. Use a dedicated least-privilege account and enter the password at the prompt:

~~~bash
docker login "$REGISTRY"
read -rp "Known image reference with @sha256:...: " IMAGE_REF
docker pull "$IMAGE_REF"
~~~

A successful login does not prove recovery. Use a previously verified digest.

## Private network connection

If the registry is LAN-only, prefer a limited subnet route through the dedicated router described in [Tailscale](09-tailscale.md). Keep the existing HTTPS name through split DNS. Alternatively install Tailscale in the guest for a dedicated tailnet endpoint; verify that the client-facing name is covered by the certificate. Neither option needs an exit node.

For a separate Ansible check, after verifying access and the fingerprint, create a local inventory:

~~~yaml
all:
  hosts:
    zot-observe:
      ansible_host: registry.example.internal
      ansible_user: existing-admin
~~~

Replace values with real ones, save as inventory/lab.local.yml and verify:

~~~bash
ansible -i inventory/lab.local.yml zot-observe -m ping
~~~

Ansible ping requires Python in the guest and authorized SSH access. Do not run bootstrap or provisioning playbooks on the existing container.

## 3. New environment only if needed

Create a dedicated Debian VM in the Proxmox GUI for stronger isolation. For LXC select unprivileged mode and backed-up storage; assess requirements before enabling nesting. Do not change the existing Zot container. For Tailscale in LXC see [Tailscale](09-tailscale.md).

The platform-compose.yml playbook creates a separate stack: it does not adopt an existing registry. Review ports, volumes, digests, certificates and backups before use; never attach existing data blindly.

## Recovery

Back up configuration, data and secrets separately in protected storage. Test restoration in isolation and verify a pull. Do not delete volumes or run garbage collection during integration.

Sources: [Zot authentication and TLS](https://zotregistry.dev/v2.1.12/articles/authn-authz/), [Proxmox guide](https://pve.proxmox.com/pve-docs/).

---
