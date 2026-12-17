---
icon: lucide/sprout
comments: true
---

# Simple setup

This simple setup is the one running today. It is a low-maintenance setup to
self-host a few services at home.

## Architecture

The following diagram gives the big picture: the two servers (the NAS and the
Raspberry Pi) and the services the setup relies on. The additional applications
are left out, as they all follow the same pattern (see
[Extend the setup](05-extend-the-setup/01-add-an-application-without-authentication/index.md){data-preview}).

![Architecture of the simple setup](images/simple-setup-architecture.svg){loading=lazy}

## Deployment

The services are deployed from the Git repository (see
[Configuration management](04-services/01-configuration-management/index.md){data-preview}):

![Deployment workflow of the simple setup](images/simple-setup-deployment.svg){loading=lazy}
