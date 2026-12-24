# 12 — Komodo and Docker socket proxy

## Boundaries

Komodo Core manages resources and users; Periphery executes operations on Docker nodes. Prefer a dedicated VM for Core and its database. Periphery with Docker access is highly privileged: the docker group is effectively root. A :ro socket mount does not make the API read-only.

## 1. Prepare Core

Follow the [official MongoDB procedure](https://komo.do/docs/setup/mongo) on a dedicated private VM with recent Docker Compose. The upstream example is a starting point, not a secure default: it may publish port 9120 and bundle Periphery with Docker socket and `/proc` access. Bind 9120 to loopback or a private IP; remove the Periphery service and its privileged mounts if this VM will run Core and the database only. Download files from one verified release tag; never commit secrets:

~~~bash
mkdir -p ~/komodo && chmod 700 ~/komodo
cd ~/komodo
read -rp "Verified Komodo release tag: " TAG
curl -fsSLo mongo.compose.yaml "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/mongo.compose.yaml"
curl -fsSLo core.env "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/core.env"
curl -fsSLo periphery.env "https://raw.githubusercontent.com/moghtech/komodo/$TAG/compose/periphery.env"
chmod 600 core.env periphery.env
~~~

Check every file against the selected release documentation. Edit core.env and periphery.env with strong unique credentials, KOMODO_HOST, protected backup paths and encryption keys; pin Core, MongoDB and any deliberately retained Periphery image by digest. Never use defaults. `docker compose config --quiet` checks Compose syntax only; it does not verify image provenance or runtime security. Configure verified TLS before remote access. Do not start bundled Periphery on the management VM unless it is an explicitly approved workload node.

~~~bash
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env config --quiet
# Only after deployment review and authorization:
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env up -d
docker compose -p komodo -f mongo.compose.yaml --env-file core.env --env-file periphery.env ps
~~~

Log in as the initial admin over the private network. Configure least-privilege users and back up the database, encryption key and Core identity key separately. Prove an isolated restore and Periphery reconnection before relying on the service. Review output and logs before sharing.

## 2. Connect another node

In Settings → Onboard create an onboarding key. Follow [Connect More Servers](https://komo.do/docs/setup/connect-servers) for the installed version: Periphery can connect outbound to Core over TLS. Keep the key in a protected file and remove it after use. Download the script from the installed release tag:

~~~bash
read -rp "Verified release tag: " TAG
curl -fsSLo setup-periphery.py "https://raw.githubusercontent.com/moghtech/komodo/$TAG/scripts/setup-periphery.py"
~~~

Inspect the tag-specific script and its `--help` before running it. The current upstream script defaults to the latest Periphery binary when no version is supplied; use a supported `--version` matching `TAG`, or stop if the selected tag cannot pin the binary. On a new authorized Docker VM (not the Proxmox host):

~~~bash
read -rp "Verified Komodo release tag (same tag used to download this script): " TAG
read -rp "Core HTTPS URL: " CORE_URL
read -rp "Komodo server name: " SERVER_NAME
read -rp "Protected onboarding file path: " KEY_FILE
sudo python3 ./setup-periphery.py --version="$TAG" --core-address="$CORE_URL" --connect-as="$SERVER_NAME" --onboarding-key-file="$KEY_FILE"
~~~

Verify OK status and server identity. Do not install Periphery on the Proxmox host: use the authorized Docker VM. Avoid public Periphery ports.

## 3. Socket proxy: limited observation

A proxy restricts endpoints but does not fully isolate Docker. Komodo deployments need write operations: do not assume a read-only proxy supports Stacks or terminals. Keep Periphery on a trusted, separate node. For a compatible observer this example publishes no ports and permits only ping/version; select a verified digest:

~~~yaml
services:
  socket-proxy:
    image: ${SOCKET_PROXY_IMAGE:?set a verified image digest}
    restart: unless-stopped
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
    environment:
      POST: "0"
      EVENTS: "0"
      PING: "1"
      VERSION: "1"
    networks: [observe]
networks:
  observe:
    internal: true
~~~

Save outside Git as compose.yml. Set SOCKET_PROXY_IMAGE to a verified tecnativa/docker-socket-proxy@sha256 reference:

~~~bash
read -rp "Verified image reference with digest: " SOCKET_PROXY_IMAGE
export SOCKET_PROXY_IMAGE
docker compose config --quiet
# Only after review and authorization:
docker compose up -d
docker compose ps
~~~

Attach only a trusted compatible client to the network; use tcp://socket-proxy:2375 only within it. Never publish 2375. Even GET on container endpoints can leak secrets; do not enable CONTAINERS or POST indiscriminately. A client able to create containers is not safely isolated by this proxy.

Sources: [Komodo setup](https://komo.do/docs/setup), [Socket proxy](https://github.com/Tecnativa/docker-socket-proxy), [Docker security](https://docs.docker.com/engine/security/).

---
