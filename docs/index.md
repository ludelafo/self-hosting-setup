---
icon: lucide/rocket
comments: true
---

# Welcome to my self-hosting setup

Notes on my self-hosting setup and the choices behind it.

## History

I have been self-hosting my own services for quite some time now. My first
self-hosting experience began around 2010, hosting a Minecraft server on my own
computer.

Shortly after, I have plugged an external hard drive to my router and set up a
simple file server to access files from my Kodi media center running on a
Raspberry Pi 2.

Since then, I've hosted various services myself (ranging from OpenMediaVault to
Proxmox) and I've learned a great deal along the way. But I have also
experimented many things and made many mistakes. I use this repository to
document my configuration and the reasoning behind it.

I have no pretension of being an expert in self-hosting, and many of my choices
are personal and subjective. I share them in the hope that they inspire others
and that my experience can be useful to someone.

My setup is a work in progress and I am always looking to improve it. I would
love to hear from you if you have any feedback, suggestions or questions.

## Objectives

I want a secure, reliable and cost-effective way to host my personal services,
easy to use day to day but flexible enough to grow.

My main objectives are:

- **Learning**: gain experience and knowledge in self-hosting and system
  administration.
- **Privacy**: keep my personal data private and secure.
- **Reliability**: keep the services available when I, or the people I host them
  for, need them.
- **Easy to use and maintain**: keep the setup simple to use, even for the
  people around me with limited technical knowledge, and simple for me to
  maintain.
- **Scalability**: add new services easily as my needs grow.

## The setup

The setup described on this website is the one I run today: the essentials,
kept simple on purpose. It is effective, easy to maintain, and one I fully
understand and can confidently manage. It is what my services and data rely on
every day. Start with
[Getting started](01-getting-started/01-required-hardware/index.md) to follow
it step by step.

The setup evolves over time. When it changes significantly, I will keep the
previous one available as an older version of this website.

### Architecture

The following diagram gives the big picture: the two servers (the NAS and the
Raspberry Pi) and the services the setup relies on. The additional applications
are left out, as they all follow the same pattern (see
[Extending the setup](05-extending-the-setup/01-add-an-application-without-authentication/index.md){data-preview}).

![Architecture of the setup](images/setup-architecture.svg){loading=lazy}

!!! note "Simplified networks"

    For readability, the diagram shows a single `traefik_network`, but each
    application actually has its own network shared with Traefik.

### Deployment

The services are deployed from the Git repository (see
[Configuration management](04-services/01-configuration-management/index.md){data-preview}):

![Deployment workflow of the setup](images/setup-deployment.svg){loading=lazy}

!!! warning "Inspiration, not instructions"

    These are my choices for my needs. Take what inspires you, but evaluate
    your own needs before copying anything: I cannot be responsible for issues
    that may arise from following this setup.
