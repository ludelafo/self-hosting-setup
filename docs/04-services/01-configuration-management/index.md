---
icon: lucide/git-branch
comments: true
---

# Configuration management

The whole setup is described in a Git repository:
[ludelafo/self-hosting-setup](https://github.com/ludelafo/self-hosting-setup).
Each application has its own directory in
[`apps`](https://github.com/ludelafo/self-hosting-setup/tree/main/apps), with
its Compose file and its configuration.

The applications are not deployed by hand. Each server runs
[Doco-CD](https://doco.cd), a lightweight GitOps tool that deploys Docker
Compose projects when a change is pushed to a Git repository. To change
something on a server, push a commit: the change is reviewed, versioned and can
be reverted.

## How it works

Doco-CD runs on each server and polls the repository every 5 minutes. When a new
commit is pushed to the `main` branch, it:

1. Fetches the new revision into its own read-only copy of the repository.
2. Decrypts the secrets of the applications (see
   [Encrypt the secrets](#encrypt-the-secrets)).
3. Runs Docker Compose for every application listed in the deployment
   configuration file of the server (see
   [Deployment configuration files](#deployment-configuration-files)),
   recreating only the containers whose configuration changed.

Doco-CD also deploys itself: a change to its own Compose file updates Doco-CD
like any other application.

As each revision is deployed from its own copy of the repository:

- The data of the applications must never be stored next to their Compose file
  (e.g. `./data`): it would be lost on the next revision. The applications use
  absolute paths on the server (e.g. `/srv/apps/<application>/...` on the NAS),
  set in the deployment configuration file.
- The secrets cannot be edited on the servers: they are committed encrypted in
  the repository.

## Deployment configuration files

Each server runs its own Doco-CD instance and reads its own deployment
configuration file, in the `apps/doco-cd` directory (`DEPLOY_CONFIG_BASE_DIR` in
`doco-cd.env`). The file is selected by the `target` of the poll configuration
of the instance: with `target: nas`, Doco-CD reads `.doco-cd.nas.yaml`.

| Server           | Target    | Deployment configuration file |
| ---------------- | --------- | ----------------------------- |
| `nas.m3w.ch`     | `nas`     | `.doco-cd.nas.yaml`           |
| `offsite.m3w.ch` | `offsite` | `.doco-cd.offsite.yaml`       |

Each file lists the Doco-CD stack of the server first, then its applications,
separated by `---`. The settings that differ between the servers (the target,
the paths, etc.) are set in the Doco-CD stack of each file, so each instance
updates itself with its own settings:

``` yaml
# Doco-CD
name: doco-cd
working_dir: apps/doco-cd
environment:
  DOCO_CD_CONTAINER_NAME: doco-cd
  DOCO_CD_POLL_CONFIG: |
    - url: https://github.com/ludelafo/self-hosting-setup.git
      reference: main
      interval: 300
      target: nas
  DOCO_CD_DATA_PATH: /srv/apps/doco-cd/data
  DOCO_CD_SOPS_AGE_KEY_PATH: /srv/apps/doco-cd/secrets/sops_age_key.txt
timeout: 120
```

An application can run on several servers: it is then added to the file of each
server, with the values (paths, domain name, etc.) of each server.

## Encrypt the secrets

The secrets (passwords, API keys, etc.) are committed in the repository, but
encrypted with [SOPS](https://getsops.io) using
[age](https://age-encryption.org) keys. They are stored in `*.secrets.env` files
next to the other `*.env` files of each application. SOPS encrypts the values,
the names of the variables stay readable.

The same secret is encrypted for several keys: one for each server and one for
each computer used to edit the secrets. This way, the keys of the servers never
leave them.

### Create the age keys

Create a key on each server and each computer that needs to read or edit the
secrets. On a server, the key is stored at the `DOCO_CD_SOPS_AGE_KEY_PATH` path
of its deployment configuration file:

``` bash
# Create the key pair (the public key is displayed)
age-keygen -o <path to the private key>

# Display the public key again
age-keygen -y <path to the private key>
```

On a server, the private key must belong to `root`: Doco-CD runs as `root`, but
without the capability to read the files of the other users.

``` bash
sudo chown root:root <path to the private key>
sudo chmod 600 <path to the private key>
```

The **public** keys (`age1...`) of every server and computer are listed in the
[`.sops.yaml`](https://github.com/ludelafo/self-hosting-setup/blob/main/apps/doco-cd/.sops.yaml)
file, in the `apps/doco-cd` directory.

!!! warning

    After adding a key, re-encrypt all the secrets and commit them before installing Doco-CD on the new server: a server can only deploy the applications whose secrets are encrypted for its key, including Doco-CD itself.

### Manage the secrets

The secrets are stored in two kinds of encrypted files:

- `*.secrets.env`: environment variables, loaded with `env_file` in the Compose
  file.
- `*.secret`: a single value, mounted as a file in the container with the
  `secrets` of the Compose file (in `/run/secrets/<name>`). The application
  reads it through a variable ending with `_FILE` (e.g.
  `ENCRYPTION_KEY_FILE=/run/secrets/encryption_key`). Unlike an environment
  variable, the value does not appear in `docker inspect`, which the socket
  proxies of Traefik and Beszel allow. They are used for the applications that
  support `_FILE` variables.

With `sops` and a personal key, from the root of the repository. The
`SOPS_CONFIG` environment variable gives the path of `.sops.yaml` (it is already
set in the development container):

``` bash
# Only outside of the development container
export SOPS_CONFIG="$PWD/apps/doco-cd/.sops.yaml"

# Encrypt a new secrets file in place (the keys come from .sops.yaml)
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

``` bash
grep -L 'ENC\[' **/*.secrets.env **/*.secret
```

Doco-CD detects the encrypted files by their content and decrypts them with the
key of the server before each deployment. If a file cannot be decrypted (e.g. it
was not encrypted for the key of the server), the deployment of the application
fails and the logs of Doco-CD name the file.

### Switch to post-quantum keys

The classic age keys (`age1...`) rely on X25519, which a future quantum computer
could break. As the repository is public, its encrypted secrets can already be
copied today and decrypted later ("harvest now, decrypt later"). The
post-quantum age keys (`age1pq1...`, ML-KEM-768 combined with X25519) protect
against this. They are created by age 1.4 or later, and supported by SOPS
3.13.3 or later, including the one built in Doco-CD.

The switch is done without interruption: each machine holds its old and its new
private keys in the same file during the transition.

On each server and computer, create a post-quantum key with a recent age (in a
container, as the `age` package of Debian is older) and add it to the file of
the private key (on a computer, the file given by `SOPS_AGE_KEY_FILE`):

``` bash
# Create the post-quantum key next to the private key (the public key is displayed)
docker run --rm -v <directory of the private key>:/keys alpine \
  sh -c 'apk add --quiet age && age-keygen -o /keys/pq.txt'

# Add it to the file of the private key, which then holds both keys
sudo sh -c 'cat <directory of the private key>/pq.txt >> <path to the private key>'
sudo rm <directory of the private key>/pq.txt
```

On a server, check that the file still belongs to `root` with the mode `600`
(see [Create the age keys](#create-the-age-keys)).

Then, from the development container:

1. Add the new public keys (`age1pq1...`) to `.sops.yaml`, next to the old ones.
2. Re-encrypt all the secrets for the old and the new keys with
   `sops updatekeys **/*.secrets.env **/*.secret`, then commit and deploy.
3. Once the deployments work, remove the old public keys from `.sops.yaml`,
   re-encrypt all the secrets again (same command), then commit and deploy.
4. Remove the old private keys from the files of the private keys: the line
   starting with `AGE-SECRET-KEY-1` and its comments above (the new key starts
   with `AGE-SECRET-KEY-PQ-1`).

!!! warning

    The secrets encrypted with the old keys stay in the history of the repository. To protect them as well, change their values (new passwords, new tokens) once the switch is done. For a restic repository, add a new password with `restic key add`, then remove the old one with `restic key remove`, so the backups stay readable. Changing the encryption key of Pocket ID would make its data unreadable: keep it.

## Install Doco-CD

Doco-CD needs Docker (see
[Containerization](../../03-software/06-containerization/index.md)) and the age
key of the server (see [Create the age keys](#create-the-age-keys)).

Doco-CD is started once with a one-shot bootstrap container. It clones the
repository, deploys every stack of the deployment configuration file of the
server (including Doco-CD itself) and exits. Afterwards, Doco-CD manages its own
stack.

On the server, with the values of the Doco-CD stack of its deployment
configuration file:

``` bash
# Bootstrap Doco-CD. Use the same version as `apps/doco-cd/compose.yaml`
# (https://github.com/kimdre/doco-cd/releases) and the target of the server.
docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v <DOCO_CD_DATA_PATH of the server>:/data \
  -v <DOCO_CD_SOPS_AGE_KEY_PATH of the server>:/run/secrets/sops_age_key:ro \
  -e SOPS_AGE_KEY_FILE=/run/secrets/sops_age_key \
  -e DEPLOY_CONFIG_BASE_DIR=/apps/doco-cd \
  -e SELF_UPDATE_ENABLED=true \
  -e POLL_CONFIG="- url: https://github.com/ludelafo/self-hosting-setup.git
  reference: main
  target: <target of the server>" \
  ghcr.io/kimdre/doco-cd:<version> apply-self --bootstrap

# Check Doco-CD is running and follow the deployments
docker logs --follow doco-cd
```

This is only done once per server, never again.

## Deploy an application

To deploy a new application, add a new document (separated by `---`) to the
deployment configuration file of the server:

``` yaml
---
# My application
name: my-application
working_dir: apps/my-application
environment:
  MY_APPLICATION_FQDN: my-application.m3w.ch
  MY_APPLICATION_CONTAINER_NAME: my-application
  MY_APPLICATION_DATA_PATH: /srv/apps/my-application/data
```

- `name` is the name of the Compose project. It cannot be changed once deployed,
  and it is not set in the `compose.yaml` file: Doco-CD sets it.
- `environment` sets the values used in the `compose.yaml` file (domain name,
  container name, absolute paths on the server, etc.), e.g.
  `${MY_APPLICATION_DATA_PATH}:/data`. The `compose.yaml` file has no `.env`
  file and no default values: all the values are set here.

Then, commit and push: the application is deployed at the next poll.

## Test a branch

Doco-CD only polls `main`, but its
[REST API](https://doco.cd/latest/Endpoints/REST-API/) can deploy any branch on
demand, without changing the deployment configuration files.

The API is not published on the server: it is only reachable from inside the
network of the Doco-CD container. Calling it requires access to Docker on the
server, which already allows to do anything Doco-CD can. The API key, stored in
the secrets of Doco-CD, only allows to trigger polls and read their results.

After pushing the branch, deploy it from the server. The Doco-CD image has no
shell nor HTTP client: a temporary curl container shares the network of Doco-CD
to reach the API (the request waits until the deployment ends):

``` bash
docker run --rm --network container:doco-cd \
  curlimages/curl:8.23.0 \
  --request POST \
  --url 'http://localhost/v1/api/poll/run?wait=true' \
  --header "x-api-key: <api key>" \
  --data '[{"url": "https://github.com/ludelafo/self-hosting-setup.git", "reference": "<branch>", "target": "<target of the server>"}]'
```

It is a one-off deployment: nothing is changed in the configuration, so there is
nothing to revert. However, the branch stays deployed until `main` moves on:

- Doco-CD never deploys a commit that is an ancestor of the deployed one. If the
  branch was created from the latest `main`, the polls of `main` are skipped
  while the branch is deployed.
- Merging the branch (or any other pull request into `main`) deploys `main`
  again at the next poll.
- To go back to `main` without merging, merge a pull request into `main`, even
  one with an empty commit (`main` is protected: it cannot be pushed to
  directly), then merge the pull request on GitHub. If GitHub refuses to merge
  it because it has no changes, change any file in it instead (for example a
  comment):

``` bash
git switch --create redeploy-main origin/main
git commit --allow-empty -m "Redeploy main"
git push --set-upstream origin redeploy-main
gh pr create --fill
```

- If the branch is behind `main`, deploying it temporarily removes the newer
  commits of `main` until the next poll. Rebase the branch on `main` first to
  test it for longer.
- If the branch changes Doco-CD itself, Doco-CD updates itself from the branch
  too.

More commands to follow and trigger the deployments are listed in the
[Doco-CD cheat sheet](../../06-miscellaneous/04-doco-cd-cheat-sheet/index.md).

??? info "Resources"

    - [Doco-CD](https://doco.cd)
    - [Doco-CD - Deploy settings](https://doco.cd/latest/Deploy-Settings/)
    - [Doco-CD - Poll settings](https://doco.cd/latest/Poll-Settings/)
    - [Doco-CD - Encryption with SOPS](https://doco.cd/latest/Advanced/Encryption/)
    - [Doco-CD - Self-updating](https://doco.cd/latest/Advanced/Self-Updating/)
    - [Doco-CD - REST API](https://doco.cd/latest/Endpoints/REST-API/)
    - [SOPS](https://getsops.io)
    - [age](https://age-encryption.org)
