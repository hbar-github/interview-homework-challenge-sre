# Challenge 5: Helm chart

Deploys the Challenge 3 server (`challenge3-server:solutions`, built in `challenge-3/`) to Kubernetes.

## Chart layout

- `values.yaml` — image repo/tag/pullPolicy, replica count, service type/port, resource requests/limits.
- `templates/deployment.yaml` — Deployment exposing container port 8080, all values parameterized.
- `templates/service.yaml` — Service routing `service.port` -> `service.targetPort` (8080 by default).
- `templates/_helpers.tpl` — shared naming (`server-chart.fullname`) and label helpers so the
  Deployment's `matchLabels`/`selector` and the Service's `selector` can never drift out of sync —
  they all `include` the same `server-chart.selectorLabels` definition.

## Validate

```bash
helm lint ./server-chart
```
```
==> Linting ./server-chart
[INFO] Chart.yaml: icon is recommended

1 chart(s) linted, 0 chart(s) failed
```

```bash
helm template server ./server-chart
```
```
---
# Source: server-chart/templates/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: server-server-chart
  labels:
    app.kubernetes.io/name: server-chart
    app.kubernetes.io/instance: server
    app.kubernetes.io/version: 0.1.0
    app.kubernetes.io/managed-by: Helm
    helm.sh/chart: server-chart-0.1.0
spec:
  type: ClusterIP
  ports:
    - port: 80
      targetPort: 8080
      protocol: TCP
      name: http
  selector:
    app.kubernetes.io/name: server-chart
    app.kubernetes.io/instance: server
---
# Source: server-chart/templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: server-server-chart
  labels:
    app.kubernetes.io/name: server-chart
    app.kubernetes.io/instance: server
    app.kubernetes.io/version: 0.1.0
    app.kubernetes.io/managed-by: Helm
    helm.sh/chart: server-chart-0.1.0
spec:
  replicas: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: server-chart
      app.kubernetes.io/instance: server
  template:
    metadata:
      labels:
        app.kubernetes.io/name: server-chart
        app.kubernetes.io/instance: server
    spec:
      containers:
        - name: server-chart
          image: "challenge3-server:solutions"
          imagePullPolicy: IfNotPresent
          ports:
            - name: http
              containerPort: 8080
              protocol: TCP
          resources:
            limits:
              cpu: 200m
              memory: 128Mi
            requests:
              cpu: 100m
              memory: 64Mi
```

## Install (verified against a local `kind` cluster)

```bash
kind load docker-image challenge3-server:solutions --name sre-challenge
helm install server ./server-chart
kubectl rollout status deployment/server-server-chart
curl -H "Challenge: orcrist.org" http://<service>:80/
```
```
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.11.15
Date: Thu, 09 Jul 2026 08:19:47 GMT
Content-type: text/html

Everything works!
```

```bash
helm uninstall server
```
