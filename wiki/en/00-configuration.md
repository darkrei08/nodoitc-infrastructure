# 00 — Initial configuration

## 1. Prepare the controller

Use Debian 12/13, including WSL. Run these commands on the controller, not on VPS hosts.

~~~bash
sudo apt update
sudo apt install -y ansible-core openssh-client git gh python3 python3-venv nano
gh auth login
mkdir -p ~/projects
cd ~/projects
gh repo clone darkrei08/nodoitc-infrastructure
cd nodoitc-infrastructure
ansible --version
git status --short --branch
~~~

If you already have a checkout, use it rather than cloning over it. Expect the correct repository and no unexpected changes.

## 2. Configure the first node

Copy the local inventory and edit addresses. These values are examples, not real IPs.

~~~bash
cp -n inventory/bootstrap.yml inventory/bootstrap.local.yml
nano inventory/bootstrap.local.yml
~~~

~~~yaml
all:
  children:
    vps:
      hosts:
        vps-01:
          ansible_host: "PUBLIC_IP_01"
        vps-02:
          ansible_host: "PUBLIC_IP_02"
        vps-03:
          ansible_host: "PUBLIC_IP_03"
~~~

~~~bash
ansible-inventory -i inventory/bootstrap.local.yml --graph
ansible-playbook -i inventory/bootstrap.local.yml playbooks/bootstrap.yml --syntax-check
~~~

Expect three hosts and valid syntax. This does not test connectivity.

## 3. Prepare identities and access

Follow the [runbook's Identity and inventory section](01-runbook.md) to generate keys. Do not overwrite existing keys. Verify the fingerprint through the provider console before accepting SSH. Copy only the public key using the provider's permitted method.

Bootstrap grants root-equivalent sudo to automation. It requires approval and a recovery console. Do not proceed on an existing host without checking accounts and backups.

## 4. Configure private networking

After Tailscale enrollment, copy and edit the inventory:

~~~bash
cp -n inventory/hosts.yml inventory/hosts.local.yml
nano inventory/hosts.local.yml
ansible-inventory -i inventory/hosts.local.yml --graph
~~~

Replace each ansible_host with its actual Tailscale IP. Restrict relays, docker_hosts and k3s_hosts to intended hosts. For Restic add under children:

~~~yaml
    backup_hosts:
      hosts:
        vps-01:
~~~

Add agent_hosts only when approved. Do not put passwords or keys in inventory.

~~~bash
ansible vps -i inventory/hosts.local.yml -m ping -u ansible --private-key ~/.ssh/nodoitc-automation --limit vps-01
~~~

Expect SUCCESS. If it fails, retain recovery access and check routing, grants, SSH and fingerprints.

## 5. Apply and verify

Follow the [runbook](01-runbook.md) for bootstrap, baseline and Tailscale, one node at a time. Configure [secrets](05-secrets.md) and test [recovery](04-recovery.md) before [services](03-services.md).

Record Git revision, host, authorization, results and unexecuted checks. Do not publish local inventories or credentials.

---
