---
icon: lucide/activity
comments: true
---

# Monitoring

The monitoring reports when something breaks, before anyone notices it. It
covers two levels:

- **The software**: are the applications up? [Gatus](https://gatus.dev) checks
  each application regularly and sends an alert on
  [Telegram](https://telegram.org/) when one is down.
- **The hardware**: how are the servers doing? [Beszel](https://beszel.dev)
  collects the resources of each server (CPU, memory, disks, temperatures,
  S.M.A.R.T. status of the disks) and of each container, with their history.

## Monitor the applications

Gatus is available at <https://gatus.m3w.ch>. Its configuration is stored in the
repository, in `apps/gatus/config`, and is split into several files:

| File                 | Content                                                 |
| -------------------- | ------------------------------------------------------- |
| `main.yaml`          | Storage, interface and alerts                           |
| `internal.yaml`      | The applications of the setup, checked every 10 minutes |
| `external.yaml`      | Websites outside of the setup, checked every 15 minutes |
| `announcements.yaml` | Announcements displayed on the status page              |

The alerts are sent to Telegram, with a bot. Create the bot with
[@BotFather](https://t.me/BotFather) and store its token and the ID of the chat
in the encrypted secrets of Gatus (`gatus.secrets.env`, as `TELEGRAM_TOKEN` and
`TELEGRAM_CHAT_ID`):

```yaml
alerting:
  telegram:
    token: ${TELEGRAM_TOKEN}
    id: ${TELEGRAM_CHAT_ID}
    default-alert:
      send-on-resolved: true
      failure-threshold: 1
      success-threshold: 1
```

Each application is an endpoint of `internal.yaml`, which reuses the default
settings of the file:

```yaml
default-internal-endpoint: &internal-defaults
  interval: 10m
  alerts:
    - type: telegram
  client:
    timeout: 10s
  group: Internal

endpoints:
  - name: Navidrome
    url: https://navidrome.m3w.ch
    <<: *internal-defaults
    conditions:
      - "[STATUS] == 200"

  # Behind the login of the reverse proxy: a 401 means it is up
  - name: qBittorrent
    url: https://qbittorrent.m3w.ch
    <<: *internal-defaults
    conditions:
      - "[STATUS] == 401"

  # The Raspberry Pi and its Tang server
  - name: Raspberry Pi
    url: icmp://192.168.1.254
    <<: *internal-defaults
    conditions:
      - "[CONNECTED] == true"

  - name: Tang
    url: http://192.168.1.254:8080/adv
    <<: *internal-defaults
    conditions:
      - "[STATUS] == 200"
```

The backups cannot be checked from outside: they report to Gatus themselves
after each backup, with an external endpoint. If no report is received for 24
hours, Gatus sends an alert (see [Backups](../07-backups/index.md)):

```yaml
external-endpoints:
  - name: resticprofile (ludelafo)
    group: Internal
    token: ${GATUS_RESTICPROFILE_LUDELAFO_TOKEN}
    heartbeat:
      interval: 24h
    alerts:
      - type: telegram
        minimum-reminder-interval: 12h
```

```yaml
---
# Gatus
name: gatus
working_dir: apps/gatus
environment:
  GATUS_FQDN: gatus.m3w.ch
  GATUS_CONTAINER_NAME: gatus
  GATUS_DATA_PATH: /srv/apps/gatus/data
```

To check, <https://gatus.m3w.ch> displays all the endpoints as healthy, and
stopping an application (`docker stop <application>`) sends an alert on Telegram
at the next check.

## Monitor the servers

Beszel is made of two parts:

- **The hub**, at <https://beszel.m3w.ch>, stores the metrics and displays them.
  The users log in with Pocket ID (see
  [Add an application with OpenID Connect](../../05-extending-the-setup/02-add-an-application-with-openid-connect/index.md)).
- **The agent**, on each server, collects the metrics and sends them to the hub.
  On the NAS, it runs in a container next to the hub. On the Raspberry Pi, it
  runs as a service (see
  [Install the Beszel agent](../../03-software/08-unlocking-the-disks-on-boot/index.md#install-the-beszel-agent)).

The agent of the NAS uses the network of the NAS (`network_mode: host`) to read
its network statistics, the Docker API to read the statistics of the containers,
and the capabilities and devices needed to read the S.M.A.R.T. status of the
disks (the NVMe SSD and the two hard disks). Each disk is also mounted in
`/extra-filesystems` to follow its usage:

```yaml
beszel-agent:
  container_name: ${BESZEL_AGENT_CONTAINER_NAME}
  image: henrygd/beszel-agent-intel:0.22.0
  restart: unless-stopped
  read_only: true
  tmpfs:
    - /tmp
  cap_drop:
    - ALL
  cap_add:
    # Read the S.M.A.R.T. data of the disks
    - SYS_RAWIO
    # Read the S.M.A.R.T. data of the NVMe SSD
    - SYS_ADMIN
    # Read the performance counters of the Intel iGPU
    - PERFMON
  security_opt:
    - no-new-privileges:true
  mem_limit: 128m
  pids_limit: 256
  devices:
    # Disks to read the S.M.A.R.T. data from
    - ${BESZEL_NVME0_DEVICE}:/dev/nvme0
    - ${BESZEL_SDA_DEVICE}:/dev/sda
    - ${BESZEL_SDB_DEVICE}:/dev/sdb
    # Intel iGPU to monitor
    - ${BESZEL_GPU_DEVICE}:/dev/dri
  env_file:
    - beszel_agent.env
  secrets:
    - agent_token
  environment:
    - BESZEL_AGENT_TOKEN_FILE=/run/secrets/agent_token
    - BESZEL_AGENT_DISABLE_SSH=true
    - BESZEL_AGENT_HUB_URL=https://${BESZEL_FQDN}
    - DOCKER_HOST=unix:///run/socket-proxy/docker.sock
  network_mode: host
  volumes:
    - beszel_socket_proxy:/run/socket-proxy:ro
    - ${BESZEL_AGENT_DATA_PATH}:/var/lib/beszel-agent
    - ${BESZEL_NVME0_PATH}:/extra-filesystems/nvme0:ro
    - ${BESZEL_SDA_PATH}:/extra-filesystems/sda:ro
    - ${BESZEL_SDB_PATH}:/extra-filesystems/sdb:ro
```

The agent does not mount the Docker socket: it reaches the Docker API through
[socket-proxy](https://github.com/wollomatic/socket-proxy), which only allows
the calls the agent needs (list and inspect the containers, read their
statistics and logs, inspect the images to check for updates), as for Traefik
(see
[Access Docker through a socket proxy](../03-reverse-proxy/index.md#access-docker-through-a-socket-proxy)).
Unlike Traefik and Dynacat, the agent uses the network of the NAS, so it cannot
share a private network with the proxy, and a TCP port would be reachable by any
process or container of the NAS. The proxy has no network (`network_mode: none`)
and exposes a Unix socket instead, in a small in-memory volume shared with the
agent only. The agent runs as `root`, but without the capabilities to bypass the
file permissions: the socket belongs to the `root` group, which is the main
group of the proxy.

```yaml
beszel-socket-proxy:
  container_name: ${BESZEL_SOCKET_PROXY_CONTAINER_NAME}
  image: wollomatic/socket-proxy:1.14.0
  restart: unless-stopped
  user: 65534:0
  group_add:
    - ${BESZEL_DOCKER_GID}
  read_only: true
  cap_drop:
    - ALL
  security_opt:
    - no-new-privileges:true
  network_mode: none
  command:
    - -proxysocketendpoint=/run/socket-proxy/docker.sock
    - -proxysocketendpointfilemode=0660
    - '-allowGET=(/v1\.[0-9]+)?/(version|containers/json|containers/[a-zA-Z0-9_.-]+/(json|stats|logs)|images/.+/json)'
  volumes:
    - /var/run/docker.sock:/var/run/docker.sock:ro
    - beszel_socket_proxy:/run/socket-proxy
```

```yaml
---
# Beszel
name: beszel
working_dir: apps/beszel
environment:
  BESZEL_FQDN: beszel.m3w.ch
  BESZEL_CONTAINER_NAME: beszel
  BESZEL_AGENT_CONTAINER_NAME: beszel-agent
  BESZEL_DATA_PATH: /srv/apps/beszel/beszel_data
  BESZEL_NVME0_PATH: /srv
  BESZEL_SDA_PATH: /srv/backups
  BESZEL_SDB_PATH: /srv/storage
  BESZEL_NVME0_DEVICE: /dev/nvme0
  BESZEL_SDA_DEVICE: /dev/disk/nas/backups
  BESZEL_SDB_DEVICE: /dev/disk/nas/storage
  BESZEL_GPU_DEVICE: /dev/dri
  BESZEL_AGENT_DATA_PATH: /srv/apps/beszel/beszel_agent_data
  BESZEL_SOCKET_PROXY_CONTAINER_NAME: beszel-socket-proxy
  BESZEL_DOCKER_GID: "973"
```

The S.M.A.R.T. data is read once a day (`BESZEL_AGENT_SMART_INTERVAL=24h` in
`beszel_agent.env`), and the disks in standby are skipped, so the agent does not
keep the disks awake (see
[Spin down the disks](../../03-software/03-power-saving/index.md#spin-down-the-disks)).
The NVMe SSD is passed with the name of its controller (`/dev/nvme0`), not of
its namespace or partitions.

The hard disks are passed with the fixed names given by a udev rule (see
[Add and encrypt additional disks](../../03-software/02-operating-system/index.md#add-and-encrypt-additional-disks)):
the names given by Linux (`/dev/sda`, `/dev/sdb`) can change from one boot to
another, while the fixed names always point to the same disks, without storing
their model and serial number in the Git repository. Inside the container, they
are always named `/dev/sda` (backups disk) and `/dev/sdb` (storage disk), like
their `/extra-filesystems` mounts.

The usage and power of the Intel iGPU are read with `intel_gpu_top`, which is
included in the `beszel-agent-intel` image. It needs the devices of the iGPU
(`/dev/dri`) and the `PERFMON` capability to read its performance counters. To
check that it works, run it in the container:

```sh
docker exec -it beszel-agent intel_gpu_top -s 3000 -l
```

To add a server, add a new system in the hub, with the name and the IP address
of the server. The hub gives the public key and the token of the agent: the key
is stored in `beszel_agent.env` (`BESZEL_AGENT_KEY`), the token in the encrypted
secret file `beszel_agent.token.secret`, read by the agent with
`BESZEL_AGENT_TOKEN_FILE`.

To check, <https://beszel.m3w.ch> displays the NAS and the Raspberry Pi as up,
with their disks, and the NAS displays the charts of its iGPU.

??? info "Resources"

    - [Gatus](https://gatus.dev)
    - [Beszel](https://beszel.dev)
    - [Beszel - GPU monitoring](https://beszel.dev/guide/gpu)
    - [Beszel - Notifications](https://beszel.dev/guide/notifications/)
