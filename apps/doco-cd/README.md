# doco-cd

> Doco-CD is a lightweight GitOps tool that automatically deploys and updates
> Docker Compose projects and Swarm stacks via webhooks or polling when a change
> is pushed to a Git repository.
>
> <https://doco.cd>

## Table of contents

- [Table of contents](#table-of-contents)
- [How it works](#how-it-works)
  - [Hosts and deployment configuration files](#hosts-and-deployment-configuration-files)
- [Pre-configuration](#pre-configuration)
  - [Set the environment variables](#set-the-environment-variables)
  - [Create the age keys](#create-the-age-keys)
  - [Configure SOPS](#configure-sops)
- [Manage secrets](#manage-secrets)
- [Run the application with Docker](#run-the-application-with-docker)
- [Deploy an application](#deploy-an-application)
  - [Add the application to doco-cd](#add-the-application-to-doco-cd)
- [Test a branch](#test-a-branch)
- [Additional resources](#additional-resources)

## How it works

doco-cd runs on each host and polls this repository every few minutes. When a
new commit is pushed to the polled branch, it:

1. Fetches the new revision into its own read-only copy of the repository (the
   "artifact storage", in `/data`).
2. Decrypts the SOPS-encrypted files (`*.secrets.env`) with the age private key
   of the host.
3. Runs Docker Compose for every application listed in the deployment
   configuration file of the host (see
   [Hosts and deployment configuration files](#hosts-and-deployment-configuration-files)),
   recreating only the containers whose configuration changed.

doco-cd also deploys itself: changes to this directory update doco-cd like any
other application, on every host.

Because each revision is deployed from its own copy of the repository:

- Data must never be stored in a relative bind mount (`./data`): it would be
  lost on the next revision. Applications use absolute paths on the host (e.g.
  `/srv/apps/<application>/...` on the NAS), set in the deployment configuration
  file of the host. The Compose files keep relative paths as defaults for local
  development.
- Secrets cannot be edited on the hosts anymore: they are committed encrypted
  with SOPS (see [Manage secrets](#manage-secrets)).

### Hosts and deployment configuration files

Each host runs its own doco-cd instance and reads its own deployment
configuration file, in this directory (`DEPLOY_CONFIG_BASE_DIR` in
`doco-cd.env`). The file is selected by the `target` of the
[poll configuration](https://doco.cd/latest/Poll-Settings/) of the instance
(`target: nas` reads `.doco-cd.nas.yaml`):

- `nas.m3w.ch`: reads [`.doco-cd.nas.yaml`](.doco-cd.nas.yaml) (target `nas`).
- `offsite.m3w.ch`: reads [`.doco-cd.offsite.yaml`](.doco-cd.offsite.yaml)
  (target `offsite`).

The app settings that differ between hosts are not in the shared `doco-cd.env`
file: they are set in the deployment configuration file of each host
(`DOCO_CD_POLL_CONFIG` value of the doco-cd stack, with the target of the host).
This way, each instance updates itself with its own settings and paths.

Each file lists the doco-cd stack of the host first, then the applications of
the host. An application can run on several hosts: add it to each file, with the
values (paths, FQDN, etc.) of each host.

## Pre-configuration

### Set the environment variables

Edit the `doco-cd.env` file to your needs (shared by all the hosts).

Edit the values of the doco-cd stack in the deployment configuration file of the
host (paths and poll configuration in `DOCO_CD_POLL_CONFIG`, with the target of
the host). In particular, set the branch to deploy from (`main` once the setup
is done).

### Create the age keys

Secrets are encrypted with [SOPS](https://getsops.io) using
[age](https://age-encryption.org) keys.

Multiple keys can be used to encrypt the same secret: one for each host and one
for the personal key of the developer. This allows to edit secrets in the
repository without having to store the keys of the hosts on the developer's
computer.

Create a key on each host and each device that needs to read/edit the secrets
(on a host, store it at the `DOCO_CD_SOPS_AGE_KEY_PATH` path of its deployment
configuration file):

```bash
# Create the key pair (the public key is displayed)
age-keygen -o ./apps/doco-cd/secrets/sops_age_key.txt
```

### Configure SOPS

Edit the [`.sops.yaml`](.sops.yaml) file of this directory and add the
**public** keys (`age1...`) of every host and developer. The public key can be
displayed again with `age-keygen -y <path to the private key>`.

After adding a key, re-encrypt all the secrets (see
[Manage secrets](#manage-secrets)) and commit them before bootstrapping the new
host: a host can only deploy the applications whose secrets are encrypted for
its key (including doco-cd itself).

## Manage secrets

Secrets are stored in `*.secrets.env` files next to the other `*.env` files of
an application, and loaded with `env_file` in the Compose file. They are
committed **encrypted**: SOPS encrypts the values, the variable names stay
readable.

When the application supports variables ending with `_FILE`, a secret is stored
alone in a `*.secret` file instead, mounted with the `secrets` of the Compose
file (in `/run/secrets/<name>`), so it does not appear in `docker inspect`.

In the development container (or anywhere with `sops` and the personal key),
from the root of the repository. `sops` does not find `.sops.yaml` by itself:
its path is given by the `SOPS_CONFIG` environment variable, already set in the
development container:

```bash
# Only outside of the development container
export SOPS_CONFIG="$PWD/apps/doco-cd/.sops.yaml"

# Encrypt a new secrets file in place (keys come from .sops.yaml)
sops encrypt --in-place apps/my-application/my-application.secrets.env

# Edit an encrypted secrets file (opens the decrypted content in an editor)
sops edit apps/my-application/my-application.secrets.env

# Display the decrypted content
sops decrypt apps/my-application/my-application.secrets.env

# Create a secret file (one value, mounted as a Docker secret) from a value
# typed in the terminal, without writing it unencrypted on the disk
read -rs VALUE && printf '%s' "$VALUE" \
  | sops encrypt --filename-override apps/my-application/my-application.my-secret.secret /dev/stdin \
  > apps/my-application/my-application.my-secret.secret && unset VALUE

# Edit or display a secret file, as the other secrets
sops edit apps/my-application/my-application.my-secret.secret

# Re-encrypt all the secrets after adding or removing a key in .sops.yaml
sops updatekeys **/*.secrets.env **/*.secret
```

Before committing, check that no secrets file is left unencrypted (this command
must not display anything):

```bash
grep -L 'ENC\[' **/*.secrets.env **/*.secret
```

doco-cd detects the encrypted files by their content and decrypts them with the
key of the host before each deployment. If a file cannot be decrypted (e.g. it
was not encrypted for the key of the host), the deployment of the application
using it fails and the logs of doco-cd name the file.

## Run the application with Docker

Do not forget to set the environment variables and create the age keys as
described in the previous section.

doco-cd is started once with a one-shot bootstrap container. It clones the
repository, deploys every stack of the deployment configuration file of the host
(including doco-cd itself) and exits. Afterwards, doco-cd manages its own stack
from the `compose.yaml` file of this directory.

In a terminal on the host, run the following commands (once per host, never
again). The values are the ones of the NAS. On another host, use the values of
its doco-cd stack: its target (e.g. `offsite`), `DOCO_CD_DATA_PATH` and
`DOCO_CD_SOPS_AGE_KEY_PATH` (the age key must already exist at this path):

```bash
# Bootstrap doco-cd. Use the same release version as `compose.yaml`
# (https://github.com/kimdre/doco-cd/releases) and the branch to deploy from in
# `reference`. Add other app settings with `-e` as needed (e.g.
# `GIT_ACCESS_TOKEN`).
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v /srv/apps/doco-cd:/data \
  -v /srv/apps/doco-cd/secrets/sops_age_key.txt:/run/secrets/sops_age_key:ro \
  -e SOPS_AGE_KEY_FILE=/run/secrets/sops_age_key \
  -e DEPLOY_CONFIG_BASE_DIR=/apps/doco-cd \
  -e SELF_UPDATE_ENABLED=true \
  -e POLL_CONFIG="- url: https://github.com/ludelafo/self-hosting-setup.git
  reference: main
  target: nas" \
  ghcr.io/kimdre/doco-cd:0.142.0 apply-self --bootstrap

# Check doco-cd is running and follow the deployments
docker logs --follow doco-cd
```

## Deploy an application

### Add the application to doco-cd

Add a new document (separated by `---`) to the deployment configuration file of
the host (see
[Hosts and deployment configuration files](#hosts-and-deployment-configuration-files)):

```yaml
---
# My application
name: my-application
working_dir: apps/my-application
environment:
  MY_APPLICATION_FQDN: my-application.m3w.ch
  MY_APPLICATION_CONTAINER_NAME: my-application
  MY_APPLICATION_DATA_PATH: /srv/apps/my-application/data
```

- `name` is the Compose project name. It cannot be changed once deployed. Do not
  set `name:` in the `compose.yaml` file: doco-cd sets it.
- `environment` sets the values used in the `compose.yaml` file (FQDN, container
  name, absolute paths of the host, etc.), e.g.
  `${MY_APPLICATION_DATA_PATH}:/data`. The `compose.yaml` file has no `.env`
  file and no default values: all the values of the stack are set here.
- Bind mounts of host files (e.g. `/var/run/docker.sock`, `/srv/storage`) keep
  working: they are resolved by Docker on the host.

Commit and push: the application is deployed at the next poll.

## Test a branch

doco-cd only polls `main`, but its
[REST API](https://doco.cd/latest/Endpoints/REST-API/) can deploy any branch on
demand, without changing `POLL_CONFIG` or the deployment configuration files.

The API is not published on the host nor through Traefik: it is only reachable
from inside the network namespace of the doco-cd container. Calling it requires
access to Docker on the host, which already allows to do anything doco-cd can.

The API is enabled by the API key stored in the `doco-cd.api-keys.secret` file.
The key only allows to trigger polls and read their results (`poll:trigger`,
`runs:read`, `jobs:read`).

Push the branch, then deploy it from a terminal on the host. The doco-cd image
has no shell nor HTTP client: a temporary curl container shares the network of
doco-cd to reach the API on `localhost` (the request waits until the deployment
ends):

```bash
docker run --rm --network container:doco-cd \
  curlimages/curl:8.23.0 \
  --request POST \
  --url 'http://localhost/v1/api/poll/run?wait=true' \
  --header "x-api-key: <api key>" \
  --data '[{"url": "https://github.com/ludelafo/self-hosting-setup.git", "reference": "<branch>", "target": "<target of the host>"}]'
```

doco-cd reads the deployment configuration file of the host in the branch and
deploys it like a regular poll. It is a one-off deployment: nothing is changed
in the configuration, so there is nothing to revert. However, the branch stays
deployed until `main` moves on:

- doco-cd never deploys a commit that is an ancestor of the deployed one, to
  avoid going back in time. If the branch was created from the latest `main`,
  the regular polls of `main` are skipped while the branch is deployed.
- Merging the branch (or any other pull request into `main`) deploys `main`
  again at the next poll.
- To go back to `main` without merging (e.g. the branch is abandoned), merge a
  pull request into `main`, even one with an empty commit. `main` is protected:
  it cannot be pushed to directly.

  ```bash
  git switch --create redeploy-main origin/main
  git commit --allow-empty -m "Redeploy main"
  git push --set-upstream origin redeploy-main
  gh pr create --fill
  ```

  Then merge the pull request on GitHub. If GitHub refuses to merge it because
  it has no changes, change any file in it instead (for example a comment).

- If the branch is behind `main` (commits were pushed to `main` after the branch
  was created), deploying it temporarily removes these commits: the next poll of
  `main` (within 5 minutes) deploys `main` again. Rebase the branch on `main`
  first to test it for longer.
- If the branch changes doco-cd itself, doco-cd updates itself from the branch
  too.

## Additional resources

- [doco-cd](https://doco.cd)
- [doco-cd - Migrating from Docker Compose](https://doco.cd/latest/Migrating-from-Docker-Compose/)
- [doco-cd - Encryption with SOPS](https://doco.cd/latest/Advanced/Encryption/)
- [doco-cd - Self-updating](https://doco.cd/latest/Advanced/Self-Updating/)
- [doco-cd - REST API](https://doco.cd/latest/Endpoints/REST-API/)
- [SOPS](https://getsops.io)
- [age](https://age-encryption.org)
