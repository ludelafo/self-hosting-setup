---
icon: lucide/ship
---

# Doco-CD cheat sheet

Common commands to follow and trigger the deployments of Doco-CD on a server.
Doco-CD is set up in the
[Configuration management](../../simple-setup/04-services/01-configuration-management/index.md)
page.

All the commands are run in a terminal on the server. In the commands below:

- `<branch>` is a branch of the repository, for example
  `149-harden-the-docker-configuration`. It must be pushed to GitHub first.
- `<target>` is the target of the server: `nas` on `nas.m3w.ch`, `offsite` on
  `offsite.m3w.ch`.
- `<container>` is the name of a container, as displayed by `docker ps`.

## Follow the deployments

```bash
# Follow the logs of Doco-CD (polls, deployments, errors)
docker logs --follow doco-cd

# Display the errors and warnings of the last 24 hours
docker logs --since 24h doco-cd 2>&1 | grep -i -E 'error|warn'

# Display the status of Doco-CD ("healthy" once started)
docker ps --filter name=doco-cd --format '{{.Names}}: {{.Status}}'

# Display the branch and the commit deployed for each container
docker ps --format 'table {{.Names}}\t{{.Label "cd.doco.deployment.target.ref"}}\t{{.Label "cd.doco.deployment.target.sha"}}'
```

## Deploy `main` now

Doco-CD polls `main` every 5 minutes. To deploy a new commit of `main` without
waiting for the next poll (no API key needed):

```bash
# Run a poll of `main` now
docker kill --signal=HUP doco-cd
```

## Use the REST API

The [REST API](https://doco.cd/latest/Endpoints/REST-API/) of Doco-CD is only
reachable from inside the network of the Doco-CD container. The Doco-CD image
has no shell nor HTTP client: a temporary curl container shares its network to
reach the API on `localhost`.

The API key is stored encrypted in `apps/doco-cd/doco-cd.secrets.env`
(`API_KEYS`). It only allows to trigger polls and read their results. On the
server, it can be read from the environment of the Doco-CD container:

```bash
# Display the API keys of Doco-CD (the value after `key:`)
docker inspect doco-cd --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -A 5 '^API_KEYS='
```

Define a shell function to call the API, for the current terminal session:

```bash
# Store the API key (the leading space keeps it out of the shell history)
 export DOCO_CD_API_KEY='<api key>'

# Call the API of Doco-CD: `doco_api <path> [curl options]`
doco_api() {
  local path="$1"
  shift
  docker run --rm --network container:doco-cd \
    curlimages/curl:8.23.0 \
    --silent --show-error \
    --header "x-api-key: $DOCO_CD_API_KEY" \
    "$@" \
    "http://localhost$path"
  echo
}
```

## Deploy a branch

Deploy a branch to test it on the server, without merging it. Doco-CD reads the
deployment configuration file of the server in the branch and deploys it like a
regular poll. The request waits until the deployment ends:

```bash
# Deploy a branch on the server
doco_api '/v1/api/poll/run?wait=true' \
  --request POST \
  --data '[{"url": "https://github.com/ludelafo/self-hosting-setup.git", "reference": "<branch>", "target": "<target>"}]'
```

The answer is `poll jobs complete` when the deployment succeeded. Otherwise, it
names the error (and the logs of Doco-CD give the details).

Push new commits to the branch, then run the same command again to deploy them.

!!! warning "The branch stays deployed until `main` moves on"

    Doco-CD never deploys a commit that is an ancestor of the deployed one. If the branch was created from the latest `main`, the polls of `main` are skipped while the branch is deployed, until a new commit is merged into `main`:

    - Merging the pull request of the branch deploys `main` again at the next poll (or right away with `docker kill --signal=HUP doco-cd`).
    - To go back to `main` without merging the branch (e.g. it is abandoned), merge any other pull request into `main`, even one with an empty commit (`git commit --allow-empty -m "Redeploy main"`): `main` is protected, so it cannot be pushed to directly.
    - If the branch is behind `main`, deploying it temporarily removes the newer commits of `main` until the next poll. Rebase the branch on `main` first to test it for longer.
    - If the branch changes Doco-CD itself, Doco-CD updates itself from the branch too.

## Check the result of the deployments

The API keeps the history of the runs (polls and deployments) in memory, until
Doco-CD restarts:

```bash
# List the last runs, with their job ID and status
doco_api '/v1/api/runs?limit=5'

# List the failed runs
doco_api '/v1/api/runs?status=failed'

# Display the details of a run (each stack deployed and its result)
doco_api '/v1/api/run/<job id>'
```

## Check a deployed application

```bash
# List the Compose projects (one per stack of the deployment configuration file)
docker compose ls

# List the containers of a stack, with their status
docker ps --all --filter label=com.docker.compose.project=<stack>

# Display the logs of a container
docker logs --tail 100 <container>

# Display when a container was deployed, and by which trigger (poll, API, etc.)
docker inspect <container> --format '{{index .Config.Labels "cd.doco.deployment.timestamp"}} {{index .Config.Labels "cd.doco.deployment.trigger"}}'
```

## Troubleshoot

| Symptom                                                       | Cause and fix                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A new commit of `main` is not deployed                        | A branch more recent than `main` is deployed (see [Deploy a branch](#deploy-a-branch)). Otherwise, check the logs of Doco-CD.                                                                                                                                           |
| The logs name an encrypted file that cannot be decrypted      | The file is not encrypted for the age key of the server. Add the public key of the server in `apps/doco-cd/.sops.yaml` and re-encrypt the secrets (see [Encrypt the secrets](../../simple-setup/04-services/01-configuration-management/index.md#encrypt-the-secrets)). |
| The API answers `401` or `403`                                | The API key is wrong or missing: check `DOCO_CD_API_KEY`.                                                                                                                                                                                                               |
| `docker run` fails with `cannot join network namespace`       | Doco-CD is not running (`docker ps --all --filter name=doco-cd`), for example while it updates itself. Wait a few seconds and try again.                                                                                                                                |
| An application cannot reach Docker (Traefik, Dynacat, Beszel) | Its socket proxy refused a call: `docker logs <application>-socket-proxy` names the method and the path.                                                                                                                                                                |
| Doco-CD does not start anymore                                | Bootstrap it again (see [Install Doco-CD](../../simple-setup/04-services/01-configuration-management/index.md#install-doco-cd)).                                                                                                                                        |

??? info "Resources"

    - [Doco-CD - REST API](https://doco.cd/latest/Endpoints/REST-API/)
    - [Doco-CD - Poll settings](https://doco.cd/latest/Poll-Settings/)
    - [Doco-CD - Self-updating](https://doco.cd/latest/Advanced/Self-Updating/)
