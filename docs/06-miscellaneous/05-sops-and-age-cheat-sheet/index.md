---
icon: lucide/key-round
comments: true
---

# SOPS and age cheat sheet

Common commands to create and edit the encrypted secrets of the repository. How
the secrets and the keys work is described in the
[Configuration management](../../04-services/01-configuration-management/index.md#encrypt-the-secrets)
page.

There are two kinds of encrypted files:

- `<application>.secrets.env`: environment variables, one `NAME=value` per line.
- `<application>.<name>.secret`: a single value, without a name.

## Before you start

All the commands are run from the root of the repository, in the development
container, with a personal age key in `apps/doco-cd/secrets/sops_age_key.txt`.

Outside of the development container, set the paths of the configuration of SOPS
and of the key first:

```bash
export SOPS_CONFIG="$PWD/apps/doco-cd/.sops.yaml"
export SOPS_AGE_KEY_FILE="$PWD/apps/doco-cd/secrets/sops_age_key.txt"
```

SOPS opens the files with `vim` by default. To use `nano` in the current
terminal:

```bash
export EDITOR="nano --nonewlines"
```

`--nonewlines` prevents `nano` from adding an empty line at the end of the file,
which would be part of the value in a `*.secret` file.

## Create or edit a secret

The same command creates a new file or edits an existing one. It opens the
decrypted content in the editor, and encrypts it when the editor is closed:

```bash
# Environment variables
sops edit apps/<application>/<application>.secrets.env

# A single value
sops edit apps/<application>/<application>.<name>.secret
```

A new file contains an example: replace all of it.

To generate a random value:

```bash
# Password
openssl rand -base64 32

# Token, with only letters and digits
openssl rand -hex 32
```

## Display a secret

```bash
# Display the decrypted content of a file
sops decrypt apps/<application>/<application>.secrets.env

# Display a single variable
sops decrypt --extract '["<NAME>"]' apps/<application>/<application>.secrets.env
```

## Encrypt an existing file

```bash
# Replace the unencrypted file with the encrypted one
sops encrypt --in-place apps/<application>/<application>.secrets.env
```

## Use SOPS without an editor

```bash
# Create a `*.secret` file from a value typed in the terminal (it is not
# displayed: paste it, then press Enter)
read -rs VALUE && printf '%s' "$VALUE" \
  | sops encrypt --filename-override apps/<application>/<application>.<name>.secret /dev/stdin \
  > apps/<application>/<application>.<name>.secret && unset VALUE

# Remove a variable from a `*.secrets.env` file
sops unset apps/<application>/<application>.secrets.env '["<NAME>"]'
```

## Check the secrets before committing

```bash
# List the files that are not encrypted: nothing must be displayed
grep -L 'ENC\[' **/*.secrets.env **/*.secret
```

Outside of the development container, run `shopt -s globstar` first, for `**` to
search in all the directories.

## Add or remove a key

Each secret is encrypted for all the public keys listed in
`apps/doco-cd/.sops.yaml`. To add a server or a computer, create its key first
(see
[Create the age keys](../../04-services/01-configuration-management/index.md#create-the-age-keys)).

```bash
# Display the public key of a private key
age-keygen -y <path to the private key>
```

Add the public key to `apps/doco-cd/.sops.yaml`, or remove it, then encrypt all
the secrets again and commit them:

```bash
sops updatekeys **/*.secrets.env **/*.secret
```

!!! warning

    A removed key can still decrypt the old versions of the secrets, which stay in the history of the repository. If the key was stolen, change the values of the secrets as well.

## Troubleshoot

| Symptom                                                             | Cause and fix                                                                                                                                                       |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `File has not changed, exiting.`                                    | The editor was closed without any change. A new file is not created in this case.                                                                                   |
| `Failed to get the data key required to decrypt the SOPS file`      | The private key is missing, or the file is not encrypted for it. Check `SOPS_AGE_KEY_FILE`, then the public keys (see [Add or remove a key](#add-or-remove-a-key)). |
| An application refuses a value that is correct in a `*.secret` file | The editor added an empty line at the end. Create the file again with `nano --nonewlines` (see [Before you start](#before-you-start)).                              |

??? info "Resources"

    - [SOPS](https://getsops.io)
    - [age](https://age-encryption.org)
