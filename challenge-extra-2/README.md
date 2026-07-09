# Challenge Extra 2: Terraform-provisioned cluster resources

## Overview

Terraform config that provisions the exact same resources as `challenge-extra-1/manifests/*.yml`,
against the `kind` cluster `sre-challenge` (see `challenge-extra-1/README.md` and the root cluster
bootstrap docs), using the `hashicorp/kubernetes` provider:

- 5 namespaces: `collector`, `integration`, `orcrist`, `monitoring`, `tools`
- `nginx-deployment` (3 replicas) + `nginx-service` in `orcrist`
- alpine placeholder pods: `pod-example-orcrist`, `pod-example-integration`, `pod-example-monitoring`
- `pod-nginx-tools` in `tools`

## Design: a flat root module

This directory is a single, flat root module — no `environments/dev|prod` split, no nested
`modules/`. That's a deliberate choice, not an oversight:

- The challenge asks for one fixed set of resources, matching `challenge-extra-1` exactly. There is
  no second environment, no variation between deployments, nothing that differs between "dev" and
  "prod" — so a multi-environment module structure would add directory layers and variable
  plumbing with nothing on the other end to abstract over.
- Every resource here (`kubernetes_namespace`, `kubernetes_deployment`, `kubernetes_service`,
  `kubernetes_pod`) is used exactly once (or once per `for_each` key), by exactly one caller. A
  `modules/namespaces`, `modules/backend` split only pays for itself when a module is reused from
  more than one place — it isn't here.
- Six top-level `.tf` files, grouped by concern (`providers.tf`, `variables.tf`, `namespaces.tf`,
  `workloads.tf`, `outputs.tf`), is the whole config. `terraform plan` output is easy to read
  top-to-bottom without jumping across module boundaries.

An earlier iteration of this repo had a full `environments/dev|prod` + `modules/backend|minikube|namespaces`
tree left over from the upstream fork's own reference solution. It was removed (`git rm -r`) and replaced
by this flat design.

## Files

```
challenge-extra-2/terraform/
├── providers.tf              # terraform + kubernetes provider block (config_path/config_context vars)
├── variables.tf               # kubeconfig_path, kube_context, namespaces, nginx_replicas
├── namespaces.tf               # kubernetes_namespace.this, for_each over var.namespaces
├── workloads.tf                 # nginx deployment+service, alpine pods, pod-nginx-tools
├── outputs.tf                    # namespaces, nginx_deployment_name, nginx_service_name
├── terraform.tfvars.example       # kube_context = "kind-sre-challenge"
└── .gitignore                      # .terraform/, *.tfstate*, tfplan (never committed)
```

## Prerequisites

```bash
export PATH="$HOME/.local/bin:$PATH"
export KUBECONFIG="$HOME/.kube/kind-sre-challenge.yaml"
```

The `kind` cluster `sre-challenge` (Task 6) must already be up. `terraform.tfvars.example` documents
the default context name; copy it to `terraform.tfvars` to override, or rely on the built-in
defaults in `variables.tf` (they already point at `~/.kube/kind-sre-challenge.yaml` /
`kind-sre-challenge`).

## Usage

All commands run from `challenge-extra-2/terraform/`.

### Format check

```
$ terraform fmt -check -diff
```

No output, exit 0 — all files were already canonically formatted.

### Init

```
$ terraform init

Initializing the backend...
Initializing provider plugins...
- Finding hashicorp/kubernetes versions matching "~> 2.30"...
- Installing hashicorp/kubernetes v2.38.0...
- Installed hashicorp/kubernetes v2.38.0 (signed by HashiCorp)
Terraform has created a lock file .terraform.lock.hcl to record the provider
selections it made above. Include this file in your version control repository
so that Terraform can guarantee to make the same selections by default when
you run "terraform init" in the future.

Terraform has been successfully initialized!

You may now begin working with Terraform. Try running "terraform plan" to see
any changes that are required for your infrastructure. All Terraform commands
should now work.

If you ever set or change modules or backend configuration for Terraform,
rerun this command to reinitialize your working directory. If you forget, other
commands will detect it and remind you to do so if necessary.
```

### Validate

```
$ terraform validate

Success! The configuration is valid.
```

### Plan

```
$ terraform plan -out=tfplan
...
Plan: 11 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + namespaces            = [
      + "collector",
      + "integration",
      + "monitoring",
      + "orcrist",
      + "tools",
    ]
  + nginx_deployment_name = "nginx-deployment"
  + nginx_service_name    = "nginx-service"

Saved the plan to: tfplan

To perform exactly these actions, run the following command to apply:
    terraform apply "tfplan"
```

11 resources = 5 namespaces + 1 deployment + 1 service + 3 alpine pods + 1 nginx tools pod.

### Apply

```
$ terraform apply tfplan

kubernetes_namespace.this["integration"]: Creating...
kubernetes_namespace.this["collector"]: Creating...
kubernetes_namespace.this["tools"]: Creating...
kubernetes_namespace.this["monitoring"]: Creating...
kubernetes_namespace.this["orcrist"]: Creating...
kubernetes_namespace.this["integration"]: Creation complete after 0s [id=integration]
kubernetes_namespace.this["orcrist"]: Creation complete after 0s [id=orcrist]
kubernetes_namespace.this["monitoring"]: Creation complete after 0s [id=monitoring]
kubernetes_namespace.this["tools"]: Creation complete after 0s [id=tools]
kubernetes_namespace.this["collector"]: Creation complete after 0s [id=collector]
kubernetes_service.nginx: Creating...
kubernetes_pod.nginx_tools: Creating...
kubernetes_deployment.nginx: Creating...
kubernetes_pod.alpine["pod-example-monitoring"]: Creating...
kubernetes_pod.alpine["pod-example-orcrist"]: Creating...
kubernetes_pod.alpine["pod-example-integration"]: Creating...
kubernetes_service.nginx: Creation complete after 0s [id=orcrist/nginx-service]
kubernetes_pod.alpine["pod-example-integration"]: Creation complete after 3s [id=integration/pod-example-integration]
kubernetes_pod.alpine["pod-example-monitoring"]: Creation complete after 3s [id=monitoring/pod-example-monitoring]
kubernetes_pod.nginx_tools: Creation complete after 7s [id=tools/pod-nginx-tools]
kubernetes_deployment.nginx: Creation complete after 8s [id=orcrist/nginx-deployment]
kubernetes_pod.alpine["pod-example-orcrist"]: Still creating... [00m10s elapsed]
kubernetes_pod.alpine["pod-example-orcrist"]: Creation complete after 13s [id=orcrist/pod-example-orcrist]

Apply complete! Resources: 11 added, 0 changed, 0 destroyed.

Outputs:

namespaces = [
  "collector",
  "integration",
  "monitoring",
  "orcrist",
  "tools",
]
nginx_deployment_name = "nginx-deployment"
nginx_service_name = "nginx-service"
```

### Verify against the cluster

```
$ kubectl get all --all-namespaces

NAMESPACE            NAME                                                      READY   STATUS    RESTARTS   AGE
integration          pod/pod-example-integration                               1/1     Running   0          15s
kube-system          pod/coredns-589f44dc88-ks88q                              1/1     Running   0          10m
kube-system          pod/coredns-589f44dc88-txq7l                              1/1     Running   0          10m
kube-system          pod/etcd-sre-challenge-control-plane                      1/1     Running   0          10m
kube-system          pod/kindnet-gmjph                                         1/1     Running   0          10m
kube-system          pod/kube-apiserver-sre-challenge-control-plane            1/1     Running   0          10m
kube-system          pod/kube-controller-manager-sre-challenge-control-plane   1/1     Running   0          10m
kube-system          pod/kube-proxy-scc7v                                      1/1     Running   0          10m
kube-system          pod/kube-scheduler-sre-challenge-control-plane            1/1     Running   0          10m
local-path-storage   pod/local-path-provisioner-855c7b7774-t9mhp               1/1     Running   0          10m
monitoring           pod/pod-example-monitoring                                1/1     Running   0          15s
orcrist              pod/nginx-deployment-76d6c7fc58-7fh2r                     1/1     Running   0          15s
orcrist              pod/nginx-deployment-76d6c7fc58-7vtxp                     1/1     Running   0          15s
orcrist              pod/nginx-deployment-76d6c7fc58-8bkv8                     1/1     Running   0          15s
orcrist              pod/pod-example-orcrist                                   1/1     Running   0          15s
tools                pod/pod-nginx-tools                                       1/1     Running   0          15s

NAMESPACE     NAME                    TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)                  AGE
default       service/kubernetes      ClusterIP   10.96.0.1      <none>        443/TCP                  10m
kube-system   service/kube-dns        ClusterIP   10.96.0.10     <none>        53/UDP,53/TCP,9153/TCP   10m
orcrist       service/nginx-service   ClusterIP   10.96.218.29   <none>        80/TCP                   15s

NAMESPACE     NAME                        DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR            AGE
kube-system   daemonset.apps/kindnet      1         1         1       1            1           kubernetes.io/os=linux   10m
kube-system   daemonset.apps/kube-proxy   1         1         1       1            1           kubernetes.io/os=linux   10m

NAMESPACE            NAME                                     READY   UP-TO-DATE   AVAILABLE   AGE
kube-system          deployment.apps/coredns                  2/2     2            2           10m
local-path-storage   deployment.apps/local-path-provisioner   1/1     1            1           10m
orcrist              deployment.apps/nginx-deployment         3/3     3            3           15s

NAMESPACE            NAME                                                DESIRED   CURRENT   READY   AGE
kube-system          replicaset.apps/coredns-589f44dc88                  2         2         2       10m
local-path-storage   replicaset.apps/local-path-provisioner-855c7b7774   1         1         1       10m
orcrist              replicaset.apps/nginx-deployment-76d6c7fc58         3         3         3       15s
```

All 5 namespaces present, `nginx-deployment` 3/3 ready, `nginx-service` up, and all 4 placeholder pods
`Running` — matching Task 8's manifest-based resources (`challenge-extra-1/manifests/`) exactly.

### Destroy

```
$ terraform destroy -auto-approve
...
Destroy complete! Resources: 11 destroyed.
```

```
$ rm -f tfplan
```

Post-destroy `kubectl get all --all-namespaces` shows only the baseline `kube-system` /
`local-path-storage` resources that ship with a fresh `kind` cluster — no leftover namespaces,
pods, deployments, or services from this module.

## Notes

- `.terraform/` (provider plugin cache, ~53MB), `terraform.tfstate*`, and `tfplan` are gitignored —
  they're local, regenerable, and shouldn't be committed. `.terraform.lock.hcl` **is** committed
  (Terraform's own convention: it pins the exact provider version/checksums).
- State is local (no remote backend) — fine for this exercise; a real deployment would move
  `provider`/state config behind a backend block, which is orthogonal to the flat-vs-module
  question above.
