#!/usr/bin/env python3
"""System information CLI: disk, cpu, ram, listening ports, top-CPU process overview."""
import argparse
import sys
import time

import psutil
from tabulate import tabulate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="myscript.py",
        usage="myscript.py [options..]",
        description="Myscript description",
        add_help=False,
    )
    group = parser.add_argument_group("Myscript options")
    group.add_argument("-d", "--disk", action="store_true", help="check disk stats")
    group.add_argument("-c", "--cpu", action="store_true", help="check cpu stats")
    group.add_argument("-p", "--ports", action="store_true", help="check listen ports")
    group.add_argument("-r", "--ram", action="store_true", help="check ram stats")
    group.add_argument("-o", "--overview", action="store_true", help="top 10 process with most CPU usage")
    return parser


def _bytes_to_gib(n: float) -> float:
    return n / (1024 ** 3)


def collect_disk_stats():
    rows = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except PermissionError:
            continue
        rows.append([
            part.device,
            part.mountpoint,
            f"{_bytes_to_gib(usage.total):.1f} GiB",
            f"{_bytes_to_gib(usage.used):.1f} GiB",
            f"{_bytes_to_gib(usage.free):.1f} GiB",
            f"{usage.percent}%",
        ])
    return rows


def print_disk_stats():
    print("=== Disk Stats ===")
    print(tabulate(collect_disk_stats(), headers=["Volume", "Mount", "Total", "Used", "Free", "Used %"]))


def collect_cpu_stats():
    freq = psutil.cpu_freq()
    return {
        "Physical Cores": psutil.cpu_count(logical=False),
        "Logical Cores": psutil.cpu_count(logical=True),
        "Total CPU Usage": f"{psutil.cpu_percent(interval=0.3)}%",
        "Current Frequency": f"{freq.current:.0f} MHz" if freq else "n/a",
    }


def print_cpu_stats():
    print("=== CPU Stats ===")
    print(tabulate(collect_cpu_stats().items(), headers=["Metric", "Value"]))


def collect_ram_stats():
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "Total": f"{_bytes_to_gib(vm.total):.2f} GB",
        "Available": f"{_bytes_to_gib(vm.available):.2f} GB",
        "Used": f"{_bytes_to_gib(vm.used):.2f} GB ({vm.percent}%)",
        "Swap Used": f"{_bytes_to_gib(swap.used):.2f} GB / {_bytes_to_gib(swap.total):.2f} GB",
    }


def print_ram_stats():
    print("=== RAM Stats ===")
    print(tabulate(collect_ram_stats().items(), headers=["Metric", "Amount (Used / Total)"]))


def collect_listening_ports():
    rows = []
    for conn in psutil.net_connections(kind="inet"):
        if conn.status != psutil.CONN_LISTEN or conn.pid is None:
            continue
        try:
            name = psutil.Process(conn.pid).name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            name = "?"
        rows.append([conn.pid, name, conn.laddr.port])
    return rows


def print_listening_ports():
    print("=== Listening Ports ===")
    rows = collect_listening_ports()
    if not rows:
        print("No listening ports visible (try running with sudo for full visibility).")
        return
    print(tabulate(rows, headers=["PID", "Process", "Port"]))


def collect_top_processes(n=10):
    procs = []
    for p in psutil.process_iter(["pid", "name"]):
        try:
            p.cpu_percent(interval=None)  # prime the internal cpu_percent sampler
            procs.append(p)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    time.sleep(0.3)  # let a real sampling window elapse before reading cpu_percent again
    rows = []
    for p in procs:
        try:
            cpu = p.cpu_percent(interval=None)
            mem = p.memory_percent()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        rows.append([p.pid, p.info["name"], f"{cpu:.2f}%", f"{mem:.2f}%"])
    rows.sort(key=lambda r: float(r[2].rstrip("%")), reverse=True)
    return rows[:n]


def print_overview():
    print("=== Top 10 by CPU ===")
    print(tabulate(collect_top_processes(10), headers=["PID", "Process Name", "CPU %", "Memory %"]))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not any(vars(args).values()):
        parser.print_help()
        return 0
    if args.disk:
        print_disk_stats()
    if args.cpu:
        print_cpu_stats()
    if args.ram:
        print_ram_stats()
    if args.ports:
        print_listening_ports()
    if args.overview:
        print_overview()
    return 0


if __name__ == "__main__":
    sys.exit(main())
