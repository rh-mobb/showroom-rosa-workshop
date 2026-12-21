# AGENTS.md — ROSA Workshop

This repository is the lab guide only. It does not deploy ROSA. RHPDS deploys it by combining this repo with a catalog item in AgnosticV and the `rosa-consolidated` config in AgnosticD.

Sibling checkouts, relative to this repo:

| Piece | Path |
|---|---|
| Catalog item `ROSA_MOBB` ("ROSA Workshop") | `../agnosticv/sandboxes-gpte/ROSA_MOBB/` |
| Deployer config `rosa-consolidated` | `../agnosticd/ansible/configs/rosa-consolidated/` |
| How this workshops directory is organized | `../AGENTS.md` |

`showroom-rosa-ops-hoe` is a different lab (ROSA Ops Hands-on Experience, catalog `ROSA_OPS_HOE`). Do not edit it for this workshop.

## What RHPDS clones

From `ROSA_MOBB/common.yaml`:

- `showroom_git_repo`: `https://github.com/rhpds/showroom-rosa-workshop.git`
- `showroom_git_ref`: `main`
- `env_type`: `rosa-consolidated`
- `rosa_deploy: true` and `rosa_deploy_hcp: true` — the catalog pre-creates a ROSA with hosted control planes cluster
- `rosa_version: latest-upgrade` and `rosa_version_base: openshift-v4.19`

Neither `dev.yaml` nor `prod.yaml` overrides the showroom ref. The next provision of dev and of prod both clone `main` on the `rhpds` repo. This checkout's `origin` push URL is `paulczar/showroom-rosa-workshop`. A push there does not change the lab RHPDS serves. Push to `rhpds/showroom-rosa-workshop` `main` to do that.

Deployer refs differ:

| Stage | File | AgnosticD `scm_ref` |
|---|---|---|
| Dev | `ROSA_MOBB/dev.yaml` | `development` |
| Prod | `ROSA_MOBB/prod.yaml` | tag `rosa-mobb-1.2.0` |

There is no `test.yaml`. AgnosticD changes on `development` affect the dev catalog only. Prod stays on the tag until someone promotes it.

## Developing the lab guide

Student pages are AsciiDoc under `content/modules/ROOT/pages/`. The outline is `content/modules/ROOT/nav.adoc`. Add a page to the nav or it will not appear.

Local preview (plain build, merged `provision-user-data.yaml`, and refreshing in-cluster Showroom) is documented in `docs/local-e2e.adoc` under **Preview lab content locally**.

Quick start:

```bash
utilities/lab-build && utilities/lab-serve   # http://localhost:8443/
```

With attrs from a provision:

```bash
export SHOWROOM_USER_DATA=../agnosticd-v2-output/<guid>/provision-user-data.yaml
utilities/lab-build && utilities/lab-serve
```

Keep both branches in `lab_2_cluster_creation.adoc` working: empty `rosa_openshift_console_url` locally without `SHOWROOM_USER_DATA`, populated when user data is merged or on RHPDS.

The Service Mesh section is OpenShift Service Mesh 3 in sidecar mode. The control plane is an `Istio` and `IstioCNI` pair with `nativeNftables: true`, because the ROSA 5 workers are RHCOS 10. Kiali uses OpenShift user-workload monitoring. There is no Elasticsearch or Jaeger install.

## Local cluster loop

End-to-end local testing of the v2 deployer is `docs/local-e2e.adoc`. That run checks out `feat/rosa-workshop-v2` in `../agnosticd-v2` and `../agnosticv`, uses an AWS Blank Open Environment, and runs `../agnosticd-v2/bin/agd`. It does not read `ROSA_MOBB/dev.yaml`. The vars file in that doc has to repeat the Showroom workload settings.

## Developing the deployment

Change the version or other catalog settings for dev only in `../agnosticv/sandboxes-gpte/ROSA_MOBB/dev.yaml`. That file overrides `common.yaml` for the dev catalog. Putting a version in `common.yaml` also changes prod.

ROSA version ids come from `rosa list versions -o json --hosted-cp`. Use `rosa_version_base: openshift-v4.<minor>` while `rosa_version` stays `latest-upgrade`, so the upgrade lab still has a target. A specific z-stream is `rosa_version: 4.<minor>.<patch>`. A bare major version such as `5` will not match.

The dev catalog picks up an AgnosticV change only after it is on `rhpds/agnosticv` `master`.

Cluster and bastion behavior belong in `../agnosticd/ansible/configs/rosa-consolidated/`. Version selection is in `install_rosa_common_pre.yml`. Defaults are in `default_vars.yml`. `software.yml` writes `rosa_openshift_console_url` into the user data that Showroom injects. The dev catalog runs this config from the AgnosticD `development` branch.
