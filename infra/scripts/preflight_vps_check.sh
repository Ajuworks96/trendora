#!/usr/bin/env bash
set -euo pipefail

echo "=== TRENDORA AI Read-Only VPS Preflight Audit ==="
echo "Date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo ""
echo "--- OS & Kernel ---"
uname -a
if [ -f /etc/os-release ]; then cat /etc/os-release; fi
echo ""
echo "--- CPU Architecture & Cores ---"
command -v lscpu >/dev/null 2>&1 && lscpu || sysctl -n hw.ncpu machdep.cpu.brand_string 2>/dev/null || true
echo ""
echo "--- Memory & Swap ---"
command -v free >/dev/null 2>&1 && free -h || vm_stat || true
echo ""
echo "--- Storage ---"
df -h
echo ""
echo "--- Listening Ports ---"
command -v ss >/dev/null 2>&1 && ss -tulpn || lsof -i -P -n | grep LISTEN || true
echo ""
echo "--- Existing Services (Nginx / Docker) ---"
command -v systemctl >/dev/null 2>&1 && systemctl is-active nginx || true
command -v docker >/dev/null 2>&1 && docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" || echo "Docker not installed or inaccessible"
