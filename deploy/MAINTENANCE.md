# Host maintenance

Manual runbook for the single-VPS topology in [`DEPLOY.md`](DEPLOY.md). These
checks are not installed by a deploy; apply them once on the host and verify
that cron and outbound mail work there. The disk alert uses cron's mail
delivery, so `MAILTO` must be a monitored address and the host must have a
working local mail transfer agent. Without mail delivery the check still runs,
but its alert cannot leave the host.

## Disk alert, weekly build-cache prune, and image retention

The steady-state disk usage on the 38 GB VPS sits around 72% (11 GB free) with
two tagged `amm-ds-portfolio` images (~7.2 GB each) on disk. A plain
`docker builder prune -f` removes only dangling cache and does not reclaim
active BuildKit layers between releases, so schedule an age-bounded
`prune -af`, enforce image retention, and alert at **80%** rather than 85%.

Create `/etc/cron.d/amm-ds-portfolio-maintenance` as root, replacing the email
address first:

```cron
SHELL=/bin/sh
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
MAILTO=ops@example.com

# Alert at or above 80% disk usage; cron mails output when an MTA is configured
# and also logs to syslog (`logger -t disk-alert`) as a no-MTA fallback.
*/15 * * * * root used=$(df -P / | awk 'NR == 2 { print $5 + 0 }'); if [ "$used" -ge 80 ]; then msg="Disk usage on / is ${used} percent (threshold 80)"; logger -t disk-alert "$msg"; echo "$msg"; fi

# Remove Docker build cache older than 7 days every Monday at 04:17 host time.
17 4 * * 1 root docker builder prune -af --filter until=168h

# Image retention every Monday at 04:32: keep the newest 2 `amm-ds-portfolio`
# tags (current + previous for rollback) and never touch any image currently
# used by a running container (`docker ps --format '{{.Image}}'`).
32 4 * * 1 root running=$(docker ps --format '{{.Image}}'); docker images --format '{{.Repository}}:{{.Tag}}' amm-ds-portfolio | awk 'NR > 2' | while read -r img; do case "$img" in *":<none>") continue ;; esac; printf '%s\n' "$running" | grep -Fxq "$img" || docker rmi "$img"; done
```

The disk check fires every 15 minutes while usage remains at or above 80%. On
hosts without a local mail transfer agent (MTA), `logger -t disk-alert` records
the warning in syslog/journald and the existing uptime workflow's health probe
serves as the external backstop (and an operator user crontab under `amm` can
mirror the same jobs to `~/.local/log/portfolio-{disk,prune}.log` when `amm` is
in the `docker` group). Do not schedule a release build at the same time as the
weekly prune.

After installation, confirm the file is root-owned and mode `0644`, then test
mail delivery and inspect usage:

```bash
echo "portfolio disk-alert test" | mail -s "portfolio disk-alert test" ops@example.com
df -h /
sudo journalctl -u cron --since "15 min ago" --no-pager
```

For disk-pressure remediation and image-retention rules, use
[`HETZNER.md`](HETZNER.md). A cron alert complements the public uptime probe;
it does not replace it.
