Objective: Build NodoITC infrastructure as code and operational documentation.
Branch: dev; delivery: private GitHub repository; test runner: CI and local checks where available.

## Specs
S1: "Create a production-ready, private GitHub repository named `darkrei08/nodoitc-infrastructure` for managing three Debian VPS instances through Infrastructure as Code, with future integration of a domestic Proxmox environment."
S2: "Support Debian 12 and 13."
S3: "Never expose credentials or private keys."
S4: "Never modify existing production servers without explicit authorization."
S5: "Create a complete English-only operational guide, starting from a freshly provisioned Debian VPS."
S6: "Implement, test, document and commit every component."
S7: "Distinguish implemented, tested and production-verified functionality."

## Tasks
- T1 S1-S4: delegated; implemented — node guards and bootstrap; unit checks pass.
- T2 S2-S5: delegated; implemented — operational and secret guides.
- T3 S1-S7: delegated; partial — optional platform, backup, GitOps and operations examples; runtime validation pending.
- T4 S1-S7: inline; partial — quality gates and publication; native review escalated, production verification pending.

## Log
L1: User requested complete private infrastructure repository, from initial phases through production; original specification in supplied attachment.
L2: The requester asked for the GitHub repository to be built from initial setup through a complete, production-ready result.
L3: The requester asked the implementer to proceed independently.
L4: The requester confirmed the GitHub CLI session and an available alternative delegation model. No VPS access was authorized.
L5: Private repository created. Independent review identified existing-account privilege risks; guards were added. Production deployment remains unverified.
L6: Native review identified secret logging, Compose ownership, audit output and APT refresh issues. Corrections passed original criteria but validation escalated a new IPv6 bind compatibility regression. No production deployment authorized.
