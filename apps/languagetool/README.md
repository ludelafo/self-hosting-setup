# LanguageTool

> LanguageTool is an Open Source proofreading software for English, French,
> German, Polish, Russian, and more than 20 other languages. It finds many errors
> that a simple spell checker cannot detect.
>
> <https://languagetool.org/dev>

## Table of contents

- [Table of contents](#table-of-contents)
- [Pre-configuration](#pre-configuration)
  - [Set the environment variables](#set-the-environment-variables)
- [Post-configuration](#post-configuration)
- [Additional resources](#additional-resources)

## Pre-configuration

### Set the environment variables

Refer to [Doco-CD](../doco-cd/README.md) documentation to set the environment
variables.

## Post-configuration

LanguageTool has no web interface, only an API without authentication. To check
that it works:

```sh
curl --data "language=en-US&text=This are a simple tset" https://languagetool.m3w.ch/v2/check
```

To use it in the browser, install the
[LanguageTool browser extension](https://languagetool.org/services#browsers) and
set `https://languagetool.m3w.ch/v2` as the other server in the experimental
settings of its options.

The AI-based rules and the synonyms are only available in the cloud version of
LanguageTool.

## Additional resources

- [LanguageTool](https://languagetool.org/dev)
- [LanguageTool HTTP server](https://dev.languagetool.org/http-server)
- [Docker image](https://github.com/Erikvl87/docker-languagetool)
