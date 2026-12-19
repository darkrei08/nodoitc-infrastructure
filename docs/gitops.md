# Standalone K3s GitOps

The optional playbook installs a fresh Argo CD instance using the community Argo Helm chart, pinned to 10.20.4. It does not upgrade existing installations or automatically register repositories or sync applications. The chart installs cluster-wide CRDs and RBAC: review its rendered resources and compatibility with the chosen K3s version before approving.

## Installation

Install Helm 3 on each approved host and verify the chart provenance independently. Confirm the host has the intended local K3s cluster and secure kubeconfig. Run playbooks/argocd.yml only after approval with argocd_install_confirm=true and argocd_kubeconfig=/etc/rancher/k3s/k3s.yaml. Check mode only reads existing cluster resources; it does not render or install the chart. The playbook refuses an existing argocd namespace or applications CRD.

The server is ClusterIP only, with TLS enabled and local admin disabled. No SSO is configured by these values: provision and review a supported SSO configuration and RBAC through a separately authorized Helm change before expecting UI/CLI login. Use authorized Kubernetes access for initial inspection. Do not expose the server publicly or commit passwords, tokens, private keys or kubeconfigs. Default authenticated RBAC is read-only; grant additional rights explicitly.

## Applications

The .example files are inert templates, not installed by the playbook. Replace the repository URL, path and immutable revision with approved values. Provision private repository credentials using an external secret-management process, never plaintext Git. Create the workloads namespace separately, then review and apply the restricted AppProject and Application manually only with authorization. Adjust the project resource allowlist to the actual workloads. No automated sync or pruning is enabled; review each diff before a manual sync. The default Argo CD project remains broad, so restrict its use through RBAC and policy.

Check pods and application health with the local kubeconfig. A successful Helm installation does not prove repository access or workload reconciliation. Plan recovery and backups before any later upgrade or removal.

## References

- https://github.com/argoproj/argo-helm
- https://argo-cd.readthedocs.io/en/stable/operator-manual/installation/
- https://argo-cd.readthedocs.io/en/stable/operator-manual/project-specification/