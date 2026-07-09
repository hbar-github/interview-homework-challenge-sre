# Challenge Extra 1: get Kubernetes resources

### Apply manifests

```bash
$ kubectl apply -f manifests/
namespace/collector created
namespace/integration created
namespace/orcrist created
namespace/monitoring created
namespace/tools created
deployment.apps/nginx-deployment created
service/nginx-service created
pod/pod-example-orcrist created
pod/pod-nginx-tools created
pod/pod-example-integration created
pod/pod-example-monitoring created
```

### Get info

- Get all namespaces.

```bash
$ kubectl get ns
NAME                 STATUS   AGE
collector            Active   19s
default              Active   6m2s
integration          Active   19s
kube-node-lease      Active   6m2s
kube-public          Active   6m2s
kube-system          Active   6m2s
local-path-storage   Active   5m56s
monitoring           Active   19s
orcrist              Active   19s
tools                Active   19s
```

- Get all pods from all namespaces.

```bash
$ kubectl get pods --all-namespaces
NAMESPACE            NAME                                                  READY   STATUS    RESTARTS   AGE
integration          pod-example-integration                               1/1     Running   0          18s
kube-system          coredns-589f44dc88-ks88q                              1/1     Running   0          5m52s
kube-system          coredns-589f44dc88-txq7l                              1/1     Running   0          5m52s
kube-system          etcd-sre-challenge-control-plane                      1/1     Running   0          6m
kube-system          kindnet-gmjph                                         1/1     Running   0          5m52s
kube-system          kube-apiserver-sre-challenge-control-plane            1/1     Running   0          6m
kube-system          kube-controller-manager-sre-challenge-control-plane   1/1     Running   0          6m
kube-system          kube-proxy-scc7v                                      1/1     Running   0          5m52s
kube-system          kube-scheduler-sre-challenge-control-plane            1/1     Running   0          6m
local-path-storage   local-path-provisioner-855c7b7774-t9mhp               1/1     Running   0          5m52s
monitoring           pod-example-monitoring                                1/1     Running   0          18s
orcrist              nginx-deployment-59c4c87bc6-4s9kq                     1/1     Running   0          19s
orcrist              nginx-deployment-59c4c87bc6-dmfvg                     1/1     Running   0          19s
orcrist              nginx-deployment-59c4c87bc6-qzgjw                     1/1     Running   0          19s
orcrist              pod-example-orcrist                                   1/1     Running   0          19s
tools                pod-nginx-tools                                       1/1     Running   0          18s
```

- Get all resources from all namespaces.

```bash
$ kubectl get all --all-namespaces
NAMESPACE            NAME                                                      READY   STATUS    RESTARTS   AGE
integration          pod/pod-example-integration                               1/1     Running   0          18s
kube-system          pod/coredns-589f44dc88-ks88q                              1/1     Running   0          5m52s
kube-system          pod/coredns-589f44dc88-txq7l                              1/1     Running   0          5m52s
kube-system          pod/etcd-sre-challenge-control-plane                      1/1     Running   0          6m
kube-system          pod/kindnet-gmjph                                         1/1     Running   0          5m52s
kube-system          pod/kube-apiserver-sre-challenge-control-plane            1/1     Running   0          6m
kube-system          pod/kube-controller-manager-sre-challenge-control-plane   1/1     Running   0          6m
kube-system          pod/kube-proxy-scc7v                                      1/1     Running   0          5m52s
kube-system          pod/kube-scheduler-sre-challenge-control-plane            1/1     Running   0          6m
local-path-storage   pod/local-path-provisioner-855c7b7774-t9mhp               1/1     Running   0          5m52s
monitoring           pod/pod-example-monitoring                                1/1     Running   0          18s
orcrist              pod/nginx-deployment-59c4c87bc6-4s9kq                     1/1     Running   0          19s
orcrist              pod/nginx-deployment-59c4c87bc6-dmfvg                     1/1     Running   0          19s
orcrist              pod/nginx-deployment-59c4c87bc6-qzgjw                     1/1     Running   0          19s
orcrist              pod/pod-example-orcrist                                   1/1     Running   0          19s
tools                pod/pod-nginx-tools                                       1/1     Running   0          18s

NAMESPACE     NAME                    TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)                  AGE
default       service/kubernetes      ClusterIP   10.96.0.1      <none>        443/TCP                  5m59s
kube-system   service/kube-dns        ClusterIP   10.96.0.10     <none>        53/UDP,53/TCP,9153/TCP   5m58s
orcrist       service/nginx-service   ClusterIP   10.96.219.28   <none>        80/TCP                   19s

NAMESPACE     NAME                        DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR            AGE
kube-system   daemonset.apps/kindnet      1         1         1       1            1           kubernetes.io/os=linux   5m56s
kube-system   daemonset.apps/kube-proxy   1         1         1       1            1           kubernetes.io/os=linux   5m58s

NAMESPACE            NAME                                     READY   UP-TO-DATE   AVAILABLE   AGE
kube-system          deployment.apps/coredns                  2/2     2            2           5m58s
local-path-storage   deployment.apps/local-path-provisioner   1/1     1            1           5m56s
orcrist              deployment.apps/nginx-deployment         3/3     3            3           19s

NAMESPACE            NAME                                                DESIRED   CURRENT   READY   AGE
kube-system          replicaset.apps/coredns-589f44dc88                  2         2         2       5m52s
local-path-storage   replicaset.apps/local-path-provisioner-855c7b7774   1         1         1       5m52s
orcrist              replicaset.apps/nginx-deployment-59c4c87bc6         3         3         3       19s
```

- Get all services from namespace `orcrist`.

```bash
$ kubectl get svc -n orcrist
NAME            TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE
nginx-service   ClusterIP   10.96.219.28   <none>        80/TCP    19s
```

- Get all deployments from `tools`.

```bash
$ kubectl get deployments -n tools
No resources found in tools namespace.
```

- Get image from `nginx` deployment on `orcrist` namespace.

```bash
$ kubectl get deployment nginx-deployment -n orcrist -o jsonpath='{.spec.template.spec.containers[*].image}'
nginx:latest
```

- Create a `port-forward` to access `nginx` pod on `orcrist` namespace.

```bash
$ export POD_NAME=$(kubectl get pods -n orcrist -l app=nginx -o jsonpath="{.items[0].metadata.name}")
$ kubectl port-forward -n orcrist "$POD_NAME" 18081:80 &
Forwarding from 127.0.0.1:18081 -> 80
Forwarding from [::1]:18081 -> 80

$ curl -sI http://localhost:18081/
HTTP/1.1 200 OK
Server: nginx/1.31.2
Date: Thu, 09 Jul 2026 08:23:24 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Wed, 17 Jun 2026 14:40:35 GMT
Connection: keep-alive
ETag: "6a32b1e3-380"
Accept-Ranges: bytes
```

Expected result: HTTP/1.1 200 OK from nginx default page — confirmed.
