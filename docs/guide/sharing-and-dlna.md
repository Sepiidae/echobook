# Sharing and DLNA

## Share a repo with people

Open the repo under **Repositories**, then in **Sharing**:

1. Choose **Person** (by username) or **Group** (a group in one of your organizations).
2. Choose the **Access**:
   - **Can read**: browse, read, listen and download;
   - **Can add and edit**: also upload and edit books;
   - **Manages**: also change the repo's settings, sharing, and delete books.
3. Select **Share**.

**Stop sharing** removes someone's access at once. The repo then shows up in their libraries in the
web client and the apps.

There are no public links: everyone you share with signs in with their own account. (The
**Sharing** page in the menu is a placeholder for now; sharing is done on each repo's page.)

## DLNA: TVs, speakers and DLNA apps

EchoBook can act as a DLNA (UPnP) media server, so smart TVs, speakers, game consoles and DLNA
apps on your **home network** can browse your audiobooks by repo, author, series and book and play
them, with covers and comic pages.

**DLNA is off by default, at two levels.** A repo appears only when both are on:

1. **The server:** the administrator sets `ECHOBOOK_DLNA_ENABLED=true` and restarts the server.
2. **Each repo:** the repo's owner opens it under **Repositories** and turns on **Share on the
   local network (DLNA)**. If the server has DLNA off, the page says so.

### Before you turn it on

DLNA has **no passwords**. Anyone on your local network who can reach it can browse and play the
shared repos. EchoBook limits the risk: DLNA runs on its own port (8200), only on local network
addresses, answers only private addresses, and serves files through unguessable links that stop
working when you stop sharing the repo. **Never forward the DLNA port or UDP port 1900 to the
internet.**

### Settings

| Setting | Default | What it does |
|---|---|---|
| `ECHOBOOK_DLNA_ENABLED` | `false` | Turns DLNA on for the server |
| `ECHOBOOK_DLNA_NAME` | `EchoBook` | The name your TV shows |
| `ECHOBOOK_DLNA_PORT` | `8200` | DLNA's TCP port (discovery always uses UDP 1900) |
| `ECHOBOOK_DLNA_INTERFACES` | the default route's private address | Which addresses to serve on, as JSON: `'["192.168.1.10"]'` |

### Where it works

DLNA devices find servers by multicast, which needs the server on your home network directly:

- **Packages (deb, rpm, MSI) and running `echobook serve` yourself:** works as is.
- **Docker:** run the server with `network_mode: host`.
- **Kubernetes:** set `dlna.enabled=true` in the Helm chart. The server then uses the node's
  network and runs as a single replica. Read the
  [chart's DLNA notes](../../deploy/helm/echobook/README.md#dlna-tvs-speakers-and-dlna-apps)
  first.

## Reading apps (OPDS)

Since server 0.5.0 and web 0.5.0, EchoBook has an **OPDS catalog** (OPDS 1.2 and 2.0), so ebook
reader apps such as KOReader, Thorium and many e-ink readers can browse and download your books.
- **Turn it on (administrators):** it is off by default. Open **Admin → Reading apps (OPDS)** in
  the web client's settings menu and switch it on.
- **Connect an app:** open **Account → Reading apps (OPDS)**. It shows the catalog's addresses
  (OPDS 1.2 and OPDS 2.0) with copy buttons, and short setup steps for KOReader, Thorium, Panels
  and Moon+ Reader.
- **App passwords:** reading apps sign in with your username and an **app password**, never your
  EchoBook password. Create one on the same page; it is shown only once. Revoke it there to sign
  that app out. App passwords only open the catalog and its downloads, and changing your password
  revokes them all.

## Planned

- Read-only WebDAV, and the desktop app sharing its downloads over DLNA.
