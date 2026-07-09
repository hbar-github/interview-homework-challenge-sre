import sys
from unittest.mock import MagicMock, patch

import myscript


def test_no_flags_prints_help(capsys):
    rc = myscript.main([])
    captured = capsys.readouterr()
    assert rc == 0
    assert "Myscript options" in captured.out


def test_disk_flag_dispatches_to_print_disk_stats():
    with patch("myscript.print_disk_stats") as mock_disk:
        myscript.main(["-d"])
    mock_disk.assert_called_once()


def test_multiple_flags_dispatch_to_multiple_sections():
    with patch("myscript.print_cpu_stats") as mock_cpu, \
         patch("myscript.print_ram_stats") as mock_ram:
        myscript.main(["-c", "-r"])
    mock_cpu.assert_called_once()
    mock_ram.assert_called_once()


def test_collect_disk_stats_formats_size_and_percentage():
    fake_part = MagicMock(device="/dev/sda1", mountpoint="/")
    fake_usage = MagicMock(total=100 * 1024**3, used=91 * 1024**3, free=9 * 1024**3, percent=91.0)
    with patch("psutil.disk_partitions", return_value=[fake_part]), \
         patch("psutil.disk_usage", return_value=fake_usage):
        rows = myscript.collect_disk_stats()
    assert rows == [["/dev/sda1", "/", "100.0 GiB", "91.0 GiB", "9.0 GiB", "91.0%"]]


def test_collect_disk_stats_skips_unreadable_mounts():
    fake_part = MagicMock(device="/dev/sr0", mountpoint="/mnt/cdrom")
    with patch("psutil.disk_partitions", return_value=[fake_part]), \
         patch("psutil.disk_usage", side_effect=PermissionError):
        rows = myscript.collect_disk_stats()
    assert rows == []


def test_collect_ram_stats_reports_used_amount_and_percentage():
    fake_vm = MagicMock(total=16 * 1024**3, available=4 * 1024**3, used=12 * 1024**3, percent=75.0)
    fake_swap = MagicMock(used=0, total=0)
    with patch("psutil.virtual_memory", return_value=fake_vm), \
         patch("psutil.swap_memory", return_value=fake_swap):
        stats = myscript.collect_ram_stats()
    assert stats["Used"] == "12.00 GB (75.0%)"
    assert stats["Total"] == "16.00 GB"


def test_collect_top_processes_sorts_by_cpu_desc_and_limits_to_n():
    procs = []
    for pid, name, cpu in [(1, "low", 5.0), (2, "high", 50.0), (3, "mid", 20.0)]:
        p = MagicMock()
        p.pid = pid
        p.info = {"name": name}
        p.cpu_percent.return_value = cpu
        p.memory_percent.return_value = 1.0
        procs.append(p)

    with patch("psutil.process_iter", return_value=procs), patch("time.sleep"):
        rows = myscript.collect_top_processes(n=2)

    assert [r[1] for r in rows] == ["high", "mid"]


def test_collect_listening_ports_skips_non_listen_and_missing_pid():
    listen_conn = MagicMock(status="LISTEN", pid=123)
    listen_conn.laddr.port = 8080
    other_conn = MagicMock(status="ESTABLISHED", pid=456)
    no_pid_conn = MagicMock(status="LISTEN", pid=None)

    fake_proc = MagicMock()
    fake_proc.name.return_value = "python3"

    with patch("psutil.net_connections", return_value=[listen_conn, other_conn, no_pid_conn]), \
         patch("psutil.CONN_LISTEN", "LISTEN"), \
         patch("psutil.Process", return_value=fake_proc):
        rows = myscript.collect_listening_ports()

    assert rows == [[123, "python3", 8080]]
