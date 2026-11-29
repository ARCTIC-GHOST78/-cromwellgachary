# Techworks.Ke server

## Start locally

Double-click `Start-Techworks.cmd`. The site uses Waitress, listens only on this computer at `http://127.0.0.1:8000`, writes its logs to `logs`, and keeps its session key in `.secret_key`.

Double-click `Stop-Techworks.cmd` to stop it.

## Create or reset the owner account

Open the Techworks.Ke folder in File Explorer and double-click `Create-Admin.cmd`. Follow the questions in the black window. Enter an email address you can use to sign in and a new password of at least 12 characters. If that email already belongs to an account, confirm the prompt to grant it admin access and reset its password. The password stays hidden while typing. Sign in at `/login`, then open `/admin` to review enquiries and manage projects. Normal sign-ups cannot view the admin panel.

## Public access

`Start-PublicPreview.cmd` opens a temporary HTTPS tunnel through localhost.run using Windows' built-in SSH client. It prints a temporary address that anyone with the link can open. Keep the terminal window open; press Ctrl+C to close the tunnel. The address can change when the tunnel restarts, and the tunnel stops when the computer or SSH session stops.

Do not share `.secret_key`, database files, or administrator credentials. Keep the computer awake and connected while serving the site.
