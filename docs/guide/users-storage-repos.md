# Users, storage and repos

EchoBook keeps books in **repos** (short for repositories): libraries that belong to a person or
an organization. Each repo lives on a **storage location**, and nobody can store books until an
administrator gives them space.

```
storage location ──► grant (space for a user, group or organization) ──► repo ──► author / series / book
```

## Users

Administrators manage accounts under **Users** in the menu (shown to administrators only).

- **Add user**: username, name, email, password, and whether they are an **Administrator**.
- **Edit**: set a new password, or switch off **Can sign in** to suspend someone. Both sign them
  out everywhere.
- **Delete**: removes the account with its own repos and sessions. Files on storage are left
  alone.

There is always at least one active administrator: the last one can't be demoted or switched off.
Self-registration and sign-in with other providers (passkeys, Google, GitHub, OIDC) are
[planned](../ARCHITECTURE.md#22-authentication).

## Organizations and groups

Under **Organizations**, administrators create an organization (a family, a club, a school). Its
members are **Owner**, **Admin** or **Member**.

- **Groups** inside an organization make sharing easier ("Kids", "Book club").
- Owners can turn on **Members must use two-factor sign-in**.
- Repos can belong to an organization instead of a person.

## Storage locations and grants

Administrators manage storage under **Storage locations** in the menu (administrators only).

1. **Add location**: a **Name**, a **Folder on the server** (for example `/srv/books`) and an
   optional **Quota in GB** for the whole location. EchoBook checks it by writing, reading and
   deleting a test file, and shows **Working** or **Not working**.
2. Open **Grants** and select **Give space**: choose a **user, group or organization** and an
   optional quota.

Users see the space they've been given, and how much they've used, under **Storage**. Uploads
over the quota are refused. Removing a location leaves the files on disk, and a location that
still holds repos can't be removed.

Today a location is a folder on the server (which can be a mounted network share). Cloud storage
(S3, Google Cloud Storage, SFTP, Google Drive, Azure) is
[planned](../ARCHITECTURE.md#23-storage).

## Repos

Under **Repositories**, select **New repository** and choose:

- a **Name** and an optional description;
- the **Storage location** (one you have space on);
- the **Owner**: you, or an organization you manage;
- an optional **Folder layout**. The default is
  `{author_sort}/{series}/{series_index:02} - {title}`, so a book lands in a folder such as
  `Le Guin, Ursula K./Earthsea/01 - A Wizard of Earthsea/`.

Each book's folder also gets a `metadata.opf` file (readable by Calibre and Audiobookshelf) and
its cover, so your library stays understandable without EchoBook.

In a repo's settings you can also rename it, change the folder layout, share it (see
[sharing and DLNA](sharing-and-dlna.md)) and turn on DLNA for it. **Delete** makes EchoBook forget
the repo; its files stay on storage.

Next: [uploading and reviewing books](uploading-and-review.md).
