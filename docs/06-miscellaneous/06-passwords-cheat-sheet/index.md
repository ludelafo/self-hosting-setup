---
icon: lucide/dices
comments: true
---

# Passwords cheat sheet

Common commands to create secure passwords and tokens in a terminal, with
[pwgen](https://github.com/tytso/pwgen). It is already installed in the
development container. To install it on Debian:

```bash
sudo apt install pwgen
```

Save the passwords in the
[password manager](../../01-getting-started/02-password-manager/index.md). Its
own generator can be used as well, in particular for the passwords that must be
remembered or typed by hand (a passphrase made of several words).

## Create a password

```bash
# A password of 32 characters (letters and digits)
pwgen --secure 32 1

# With symbols, if the application requires them
pwgen --secure --symbols 32 1

# Without the characters that look the same (e.g. `0` and `O`), to type it by hand
pwgen --secure --ambiguous 32 1
```

The first number is the length, the second one is the number of passwords.

!!! warning

    Always use `--secure`. By default, `pwgen` creates passwords that are easier to remember, but also easier to guess.

Avoid the symbols in the `*.env` files: some of them have a special meaning
(e.g. `$` or `#`), and would change the value. A longer password without symbols
is as secure.

## Create a token

A token is only used between applications, and never typed by hand: it can be
longer.

```bash
pwgen --secure 64 1
```

To store it encrypted in the repository, see the
[SOPS and age cheat sheet](../05-sops-and-age-cheat-sheet/index.md#create-or-edit-a-secret).

??? info "Resources"

    - [pwgen](https://github.com/tytso/pwgen)
