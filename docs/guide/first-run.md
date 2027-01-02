# First run and the administrator account

## Create the administrator

Open the web client (for example <http://localhost:8081>). A new server has no accounts yet, so
you see **first-run setup**: "Create the first administrator account for this server."

1. Fill in **Username**, and optionally **Your name** and **Email**.
2. Enter a **Password** (at least 10 characters) and repeat it.
3. Select **Create administrator**. You are signed in straight away.

Setup runs only once. It also creates a storage location called **Server library** (the `library`
folder in the server's data folder) and gives the administrator space on it, so you can make a
repo and upload right away.

**Without the web client**, create the administrator on the server's command line:

```sh
echobook admin create --username admin --email admin@example.com   # asks for the password
```

In Docker: `docker compose -f deploy/docker-compose.yml --env-file deploy/.env exec server echobook admin create --username admin`.
This doesn't create the Server library location; add one under **Storage locations** (see
[users, storage and repos](users-storage-repos.md)).

## Signing in

Sign in with your **Username or email** and **Password**. After 10 wrong attempts the account is
locked for 15 minutes.

## Turn on two-factor sign-in (recommended)

1. Open the account menu at the top right and choose **My account**.
2. Under **Two-factor sign-in**, select **Turn on**.
3. Scan the QR code with an authenticator app (or enter the key shown under "Can't scan it?"),
   then type the **Code** it shows.
4. Save the **recovery codes** somewhere safe, then select **I've saved them**. Each code works
   once, in place of an authenticator code.

From then on, sign-in asks for a code. **New recovery codes** replaces the old set.
An organization can require two-factor sign-in for its members (see
[users, storage and repos](users-storage-repos.md)).

## Your account page

**My account** also lets you:

- change your name and email;
- change your password (this signs out your other devices);
- see your **Signed-in devices**, such as "Firefox on macOS (web)" or a phone, and sign any of
  them out.

Next: [users, storage and repos](users-storage-repos.md).
