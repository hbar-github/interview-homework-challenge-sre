# Challenge Extra 3: Test the Helm chart

Uses [helm-unittest](https://github.com/helm-unittest/helm-unittest) instead of chart-testing: it
renders templates and asserts on the resulting YAML entirely offline, no live cluster required, which
keeps this test suite fast and independent of `challenge-extra-1`/`challenge-extra-2`'s cluster state.

## Install

```bash
helm plugin install --verify=false https://github.com/helm-unittest/helm-unittest
```

(Plugin source doesn't support signature verification; `--verify=false` skips it.)

## Test suites

- `challenge-5/server-chart/tests/deployment_test.yaml` — container port, image repository:tag
  templating, replica count.
- `challenge-5/server-chart/tests/service_test.yaml` — target port, default `ClusterIP` type, and that
  `service.type` is actually honored when overridden.

## Run

```bash
helm unittest challenge-5/server-chart
```

```
### Chart [ server-chart ] challenge-5/server-chart

 PASS  test deployment	challenge-5/server-chart/tests/deployment_test.yaml
 PASS  test service	challenge-5/server-chart/tests/service_test.yaml

Charts:      1 passed, 1 total
Test Suites: 2 passed, 2 total
Tests:       6 passed, 6 total
Snapshot:    0 passed, 0 total
Time:        4.347681ms
```
