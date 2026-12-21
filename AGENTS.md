# AGENTS.md — ROSA Workshop

This repository is the lab guide only. It does not deploy ROSA.

The map of the three repositories, the catalog item, and the `agd` inner loop is `docs/infrastructure.adoc`. The provision and destroy commands, the secrets file, and the open-environment billing failure are `docs/local-e2e.adoc`. Follow those two documents. The rules below are the ones that are easy to get wrong.

## Checkouts

`agd` looks one directory above `agnosticd-v2`. The clones are siblings of this repo:

| Piece | Path |
|---|---|
| Deployer for the local loop | `../agnosticd-v2/` on `feat/rosa-workshop-v2` |
| Catalog item `ROSA_MOBB` ("ROSA Workshop") | `../agnosticv/sandboxes-gpte/ROSA_MOBB/` |
| Vars file `--config openshift-cluster-rosa` | `../agnosticd-v2-vars/openshift-cluster-rosa.yml` |
| Account secrets `--account open` | `../agnosticd-v2-secrets/secrets-open.yml` |
| Output for a GUID | `../agnosticd-v2-output/<guid>/` |
| Deployer a catalog order uses today | `../agnosticd/ansible/configs/rosa-consolidated/` |

Clone `https://github.com/rhpds/agnosticd-v2.git` and `https://github.com/rhpds/agnosticv.git` into the parent of this repo when those directories are absent, then check out `feat/rosa-workshop-v2` in each. `./bin/agd setup` from `../agnosticd-v2` creates the vars, secrets, and output directories.

`showroom-rosa-ops-hoe` is a different lab (catalog `ROSA_OPS_HOE`). Do not edit it for this workshop.

## Catalog order and the local loop

These are different deployers.

- A demo.redhat.com order of ROSA Workshop uses `redhat-cop/agnosticd` and `env_type: rosa-consolidated`. Dev ref is `development` (`dev.yaml`). Prod ref is tag `rosa-mobb-1.2.0` (`prod.yaml`). There is no `test.yaml`. Do not invent one.
- `./bin/agd` uses `agnosticd-v2` and config `openshift-cluster`. It does not read `ROSA_MOBB/dev.yaml`. Showroom, JDK, and ROSA version for a local cluster have to be in the vars file. The runbook sample is the source for that file.
- `ROSA_MOBB` does not set `__meta__.deployer.scm_url`. The platform default remains `https://github.com/redhat-cop/agnosticd.git`. Pointing `scm_ref` at a branch does not switch the order onto `agnosticd-v2`.
- `dev.yaml` overrides `common.yaml` for the dev catalog only. A value in `common.yaml` also changes prod. `purpose: development` is a cost tag, not a git branch.
- A catalog change is live on demo.redhat.com only after it is on `rhpds/agnosticv` `master`. Do not move the prod tag unless the task is a promotion.
- Read `git remote -v` before pushing. A push to a fork does not change the lab RHPDS clones. The local loop's Showroom repo is `ocp4_workload_showroom_content_git_repo` in the vars file (`rh-mobb/showroom-rosa-workshop`, ref `dev`). Prod `common.yaml` clones `rhpds/showroom-rosa-workshop` `main`.

## Where to edit

| Change | Edit |
|---|---|
| Lab pages, navigation, screenshots | `content/modules/ROOT/pages/` and `nav.adoc`. A page missing from the nav does not appear. |
| This account's ROSA version, bastion packages, Showroom git ref | `../agnosticd-v2-vars/openshift-cluster-rosa.yml` |
| How the hosted control plane is built | `../agnosticd-v2/ansible/roles/host_ocp4_rosa_install/` |
| Bastion and workload wiring for every local provision | `../agnosticd-v2/ansible/configs/openshift-cluster/` |
| Who can order the dev item, dev deployer ref | `../agnosticv/sandboxes-gpte/ROSA_MOBB/dev.yaml` |
| What every stage, including prod, installs | `common.yaml` in that same directory |
| The cluster a catalog order builds today | `../agnosticd/ansible/configs/rosa-consolidated/` |

ROSA version ids come from `rosa list versions -o json --hosted-cp`. Keep `rosa_version: latest-upgrade` and set `rosa_version_base` to a real `openshift-v<major>.<minor>` so the upgrade lab has a target. A bare major such as `5` does not match. The vars file and `common.yaml` are allowed to name different versions. The bastion on the v2 path is RHEL 10. Use `java-21-openjdk-devel`. `java-17-openjdk-devel` is not in that AppStream.

`control_plane_instance_count: 0` and `worker_instance_count: 0` are hosted control planes. Workers come from the ROSA machine pool.

## agd

Run `../agnosticd-v2/bin/agd` from `../agnosticd-v2`.

```bash
./bin/agd provision --guid <guid> --config openshift-cluster-rosa --account open
./bin/agd destroy   --guid <guid> --config openshift-cluster-rosa --account open
```

Provision is about 45 minutes. Destroy is about 30 minutes. Run them where the process survives the whole play. The log is `../agnosticd-v2-output/<guid>/<guid>.log`.

Use a new GUID when the AWS account changes. Terraform state in the output directory is what the next destroy acts on. Destroy the GUID before the AWS Blank Open Environment is retired. Deleting that account does not delete the hosted control plane.

`provision-user-data.yaml` is the source for bastion host, password, and console URL. `provision-user-info.yaml` appends messages, so a rerun can show two passwords.

The AWS account comes from catalog item `sandboxes-gpte/SANDBOX_OPEN` ("AWS Blank Open Environment"). Secrets stay in `secrets-open.yml` and out of git. Do not set `aws_session_token`. `rosa_token` is an offline token (`rosa token --refresh`, or the token from https://console.redhat.com/openshift/token/rosa). `rosa token` without `--refresh` expires during the provision.

## Showroom

Local preview: `utilities/lab-build && utilities/lab-serve` at http://localhost:8443/. With provision facts:

```bash
export SHOWROOM_USER_DATA=../agnosticd-v2-output/<guid>/provision-user-data.yaml
utilities/lab-build && utilities/lab-serve
```

Keep both branches of `lab_2_cluster_creation.adoc` working: empty `rosa_openshift_console_url` without `SHOWROOM_USER_DATA`, and the provisioned path when user data is merged.

A running Showroom keeps the commit it cloned at start. After a push to the configured ref, restart `deploy/showroom` in namespace `showroom-<guid>`. `utilities/lab-serve` does not run Execute blocks or Wetty.

## Service Mesh

The Service Mesh section is OpenShift Service Mesh 3 in sidecar mode. The control plane is an `Istio` and `IstioCNI` pair with `nativeNftables: true`, because the ROSA 5 workers are RHCOS 10. The Kiali resource stays in `istio-system`. Kiali Operator 2.33 only reconciles that namespace when the `kiali-ossm` subscription sets `KIALI_CR_ALLOWED_NAMESPACES` to `openshift-operators,istio-system`. Grafana is disabled. Kiali uses OpenShift user-workload monitoring. There is no Elasticsearch or Jaeger install. The ingress gateway pod needs `app` and `version` labels.
