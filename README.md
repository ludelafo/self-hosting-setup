# ludelafo's self-hosting setup

[![Website](https://img.shields.io/badge/website-GitHub_Pages-green)](https://ludelafo.github.io/self-hosting-setup/)
[![Licence](https://img.shields.io/github/license/ludelafo/self-hosting-setup)](./LICENSE.md)
[![GitHub Discussions](https://img.shields.io/github/discussions/all/ludelafo/self-hosting-setup)](https://github.com/ludelafo/self-hosting-setup/discussions)

Notes on my self-hosting setup and the choices behind it.

## Migration

Changes made in the repository that need manual steps on the NAS before (or
right after) they are merged into `main`. Doco-CD redeploys every stack as soon
as `main` changes, so do the "before merging" steps first. Remove this section
once the migration is done.

### Before merging

1. Encrypt the secrets of the new `heaspery` applications:
   - Set a real `RESTIC_PASSWORD` and `GATUS_RESTICPROFILE_TOKEN` in
     `apps/resticprofile/resticprofile.heaspery.secrets.env` (it still contains
     `CHANGE_ME` and is not encrypted), then encrypt it:
     `sops encrypt --in-place apps/resticprofile/resticprofile.heaspery.secrets.env`.
   - Add `GATUS_RESTICPROFILE_HEASPERY_TOKEN` (same value as the token above)
     with `sops edit apps/gatus/gatus.secrets.env`.
2. Create the `heaspery` user in Pocket ID (used by `syncthing-heaspery`).
3. In Pocket ID, check that the callback URLs of the OIDC client accept the new
   Syncthing domains (`syncthing-ludelafo.m3w.ch` and
   `syncthing-heaspery.m3w.ch`, instead of `syncthing.ludelafo.m3w.ch`).
4. Give the hard disks a fixed name for the Beszel agent (`/dev/disk/nas/...`),
   with the `name_disk` function of
   [Add and encrypt additional disks](docs/simple-setup/03-software/02-operating-system/index.md#add-and-encrypt-additional-disks),
   and check with `ls -l /dev/disk/nas/`.
5. Move the data of the applications to the NVMe SSD (`/srv/apps`):

   ```bash
   # Stop all the containers, so the databases are copied in a consistent state
   docker stop $(docker ps --quiet)

   # Copy the data of the applications and the Syncthing configuration
   sudo rsync --archive --hard-links --acls --xattrs /srv/storage/private/debian/apps/ /srv/apps/
   sudo rsync --archive --hard-links --acls --xattrs /srv/storage/private/ludelafo/apps/syncthing/config/ /srv/apps/syncthing-ludelafo/config/

   # Prepare the directories of the new heaspery Syncthing instance
   sudo install --directory --owner 1002 --group 100 /srv/apps/syncthing-heaspery/config
   sudo install --directory --owner heaspery --group users /srv/storage/private/heaspery/data
   ```

### Merge and redeploy

1. Merge into `main`, then bootstrap Doco-CD again. Do not only start it with
   `docker start doco-cd`: the running version looks for its deployment
   configuration file in `hosts/nas.m3w.ch`, which does not exist anymore (it is
   now in `apps/doco-cd`), so it would not deploy anything. The bootstrap
   redeploys the stacks, including Doco-CD, with the new paths and domains:

   ```bash
   docker run --rm \
     -v /var/run/docker.sock:/var/run/docker.sock \
     -v /srv/apps/doco-cd/data:/data \
     -v /srv/apps/doco-cd/secrets/sops_age_key.txt:/run/secrets/sops_age_key:ro \
     -e SOPS_AGE_KEY_FILE=/run/secrets/sops_age_key \
     -e DEPLOY_CONFIG_BASE_DIR=/apps/doco-cd \
     -e SELF_UPDATE_ENABLED=true \
     -e POLL_CONFIG="- url: https://github.com/ludelafo/self-hosting-setup.git
     reference: main
     target: nas" \
     ghcr.io/kimdre/doco-cd:0.139.0 apply-self --bootstrap
   ```

   If Doco-CD already runs on the offsite server, stop it and do the same there,
   with `target: offsite` and the paths of `apps/doco-cd/.doco-cd.offsite.yaml`.
2. Start the containers that are still stopped (stacks without changes):
   `docker ps --all --filter status=exited`, then `docker start <container>`.
3. Check the applications, Gatus and the Beszel S.M.A.R.T. data.
4. Check that Doco-CD recreates Traefik when only its configuration changes (the
   `configs` of `apps/traefik/compose.yaml`; Docker Compose alone does not):
   change a harmless value (for example `max-age` of the
   `Strict-Transport-Security` header), push it, then check that the container
   was recreated (`docker ps` shows a recent creation time) and that the header
   changed (`curl -sI https://traefik.m3w.ch | grep -i strict`). If it was not
   recreated, add `force_recreate: true` to the Traefik stack of
   `apps/doco-cd/.doco-cd.nas.yaml`.

### After merging

1. Update the Syncthing bookmarks and the devices that use the web interface
   (`https://syncthing-ludelafo.m3w.ch`).
2. Remove `ludelafo` and `heaspery` from the `docker` group:
   `sudo gpasswd --delete ludelafo docker` and
   `sudo gpasswd --delete heaspery docker`.
3. Create the private directory of `heaspery` and the `~/storage` links (see the
   `add_user` function of
   [Users and groups](docs/simple-setup/03-software/06-users-and-groups/index.md)):

   ```bash
   for user in ludelafo heaspery; do
       sudo install --directory --mode 0700 --owner "$user" --group "$user" "/srv/storage/private/$user"
       sudo ln --symbolic "/srv/storage/private/$user" "/home/$user/storage"
   done
   ```

4. Check that the storage disk spins down now that the applications no longer
   use it (see
   [Spin down the disks](docs/simple-setup/03-software/02-operating-system/index.md#spin-down-the-disks)).
5. Delete the old directories: `/srv/storage/private/debian/apps` and
   `/srv/storage/private/ludelafo/apps`.
