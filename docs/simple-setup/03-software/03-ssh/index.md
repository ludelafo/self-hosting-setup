---
icon: lucide/square-terminal
comments: true
---

# SSH

SSH is used to log in to the NAS and configure it remotely.

## First connection

The SSH server is installed with the "SSH server" option of the
[software selection](../02-operating-system/index.md#software-selection). For
the first connection, log in with the password of the `debian` user, using the
IP address given to the server by the router:

```bash
ssh debian@<ip address>
```

## Add the SSH keys

Add the public SSH keys of the GitHub accounts allowed to log in, so no password
is needed anymore:

```bash
# Create the SSH directory
install --directory --mode 0700 ~/.ssh

# Add the SSH keys of the GitHub accounts
curl --fail --silent --show-error https://github.com/ludelafo.keys >> ~/.ssh/authorized_keys
curl --fail --silent --show-error https://github.com/heaspery.keys >> ~/.ssh/authorized_keys

# Ensure the permissions are correct
chmod 0600 ~/.ssh/authorized_keys
```

To check, log out and log in again: no password is asked.

## Disable the password authentication

Once the keys work, disable the password authentication, so only the SSH keys
can be used to log in. The `root` user cannot log in with SSH either, as the
`debian` user can use `sudo`.

!!! warning

    Keep the current SSH session open until the new configuration is checked from a second session. If something is wrong, it can still be fixed from the first one.

```bash
# Allow only SSH keys to log in, and not as `root`
sudo tee /etc/ssh/sshd_config.d/00-disable-password-authentication.conf > /dev/null << 'EOF'
# Allow only SSH keys to log in
AuthenticationMethods publickey

# Refuse logins as `root`, even with an SSH key
PermitRootLogin no
EOF

# Check the configuration
sudo sshd -t

# Reload the SSH server to apply the changes
sudo systemctl reload ssh
```

To check, `ssh -o PubkeyAuthentication=no debian@<ip address>` from another
computer is refused with `Permission denied (publickey)`.
