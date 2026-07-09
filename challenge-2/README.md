# Challenge 2: System information CLI

`myscript.py` is a single-file CLI (argparse + psutil + tabulate) that reports disk, CPU, RAM,
listening-port, and top-CPU-process information.

## Setup

```bash
cd challenge-2
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python3 myscript.py
```
```
usage: myscript.py [options..]

Myscript description

Myscript options:
  -d, --disk      check disk stats
  -c, --cpu       check cpu stats
  -p, --ports     check listen ports
  -r, --ram       check ram stats
  -o, --overview  top 10 process with most CPU usage
```

## Examples

### Disk Stats

```bash
python3 myscript.py -d
```
```
=== Disk Stats ===
Volume    Mount             Total       Used      Free       Used %
--------  ----------------  ----------  --------  ---------  --------
/dev/sdd  /                 1006.9 GiB  73.9 GiB  881.8 GiB  7.7%
/dev/sdd  /mnt/wslg/distro  1006.9 GiB  73.9 GiB  881.8 GiB  7.7%
/dev/sdd  /var/lib/docker   1006.9 GiB  73.9 GiB  881.8 GiB  7.7%
```

### CPU Stats

```bash
python3 myscript.py -c
```
```
=== CPU Stats ===
Metric             Value
-----------------  --------
Physical Cores     7
Logical Cores      14
Total CPU Usage    3.6%
Current Frequency  2918 MHz
```

### RAM Stats

```bash
python3 myscript.py -r
```
```
=== RAM Stats ===
Metric     Amount (Used / Total)
---------  -----------------------
Total      15.62 GB
Available  9.72 GB
Used       5.57 GB (37.7%)
Swap Used  1.84 GB / 8.00 GB
```

### Listening Ports

```bash
python3 myscript.py -p
```
```
=== Listening Ports ===
   PID  Process       Port
------  ----------  ------
   761  MainThread   16291
134083  MainThread   39919
   761  MainThread   35969
   462  MainThread   45683
```

### Top 10 by CPU

```bash
python3 myscript.py -o
```
```
=== Top 10 by CPU ===
    PID  Process Name             CPU %    Memory %
-------  -----------------------  -------  ----------
2402453  claude                   9.90%    3.31%
 134083  MainThread               6.60%    5.08%
      1  init(ubuntu-22)          0.00%    0.01%
      8  s3fs                     0.00%    2.98%
     14  init                     0.00%    0.01%
     31  dnsmasq                  0.00%    0.01%
     43  dockerd                  0.00%    0.35%
     50  cron                     0.00%    0.01%
     63  containerd               0.00%    0.23%
    336  containerd-shim-runc-v2  0.00%    0.05%
```

## Design notes

- Single flat module, no package: five independent `-flag` switches don't need a plugin architecture,
  so a package with per-metric submodules would just be indirection without payoff.
- `collect_*()` / `print_*()` are split on purpose: `collect_*()` is pure data (testable without a
  terminal), `print_*()` does formatting + I/O. This is what makes the pytest suite in
  `test_myscript.py` possible without mocking stdout for every assertion.
- `-p/--ports` degrades gracefully without root: unresolvable process names show as `?` instead of
  crashing, and an empty result set prints a hint to re-run with `sudo` instead of an empty table.
- `collect_top_processes()` takes two `cpu_percent()` samples with a real sleep between them, because
  psutil's non-blocking `cpu_percent(interval=None)` returns `0.0` on the very first call per process —
  a single-pass reading would report 0% CPU for every process every time.

## Tests

```bash
python3 -m pytest test_myscript.py -v
```
```
============================= test session starts ==============================
platform linux -- Python 3.10.12, pytest-9.1.1, pluggy-1.6.0 -- /REPOS/test/interview-homework-challenge-sre/challenge-2/venv/bin/python3
cachedir: .pytest_cache
rootdir: /REPOS/test/interview-homework-challenge-sre/challenge-2
collecting ... collected 8 items

test_myscript.py::test_no_flags_prints_help PASSED                       [ 12%]
test_myscript.py::test_disk_flag_dispatches_to_print_disk_stats PASSED   [ 25%]
test_myscript.py::test_multiple_flags_dispatch_to_multiple_sections PASSED [ 37%]
test_myscript.py::test_collect_disk_stats_formats_size_and_percentage PASSED [ 50%]
test_myscript.py::test_collect_disk_stats_skips_unreadable_mounts PASSED [ 62%]
test_myscript.py::test_collect_ram_stats_reports_used_amount_and_percentage PASSED [ 75%]
test_myscript.py::test_collect_top_processes_sorts_by_cpu_desc_and_limits_to_n PASSED [ 87%]
test_myscript.py::test_collect_listening_ports_skips_non_listen_and_missing_pid PASSED [100%]

============================== 8 passed in 0.03s ===============================
```