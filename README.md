# ⁕ Epilog

**A daily email with the Instagram feed you care about — so you can keep up without opening the app.**

Every morning, Epilog sends you one calm email with what your chosen accounts posted: the photos, full captions, every image in multi-photo posts, and a link to watch videos in the app. It runs on your own computer, uses Instagram's official API, and sends from your own Gmail. Nothing else is involved.

<p align="center"><img src="docs/email-preview.jpg" width="360" alt="An Epilog email: a column of posts grouped by account, each with its photo and caption"></p>

Free and open source (MIT). Made by [Kara Valdon](https://karavaldon.com/work/epilog).

---

## What it can and can't do

- ✅ Posts, multi-photo posts and Reels from **Business and Creator accounts**, which covers most brands, shops, artists, musicians, publications and public figures
- ✅ Add or remove accounts by **replying to any Epilog email**
- ❌ **Personal accounts.** Instagram's API doesn't allow reading them. Epilog tells you which accounts on your list are personal.
- ❌ Stories, and anything that would need scraping. Epilog only uses Instagram's official API, so it doesn't break Instagram's terms or put your account at risk.

## What you'll need

- **A Mac or Linux computer.** It needs to be awake at delivery time; if it's asleep, your epilog arrives when it wakes.
- **An Instagram account switched to Creator or Business.** This is free. It needs to stay
  professional while you use Epilog: switching back to personal stops it working.
- **A Facebook Page linked to that Instagram account.** A placeholder Page is fine; nobody needs to see it.
- **A free Meta developer account**, to create a small personal app
- **Gmail** with 2-Step Verification turned on

Setup takes **20–30 minutes** the first time. Most of that is on Meta's website, and the setup assistant walks you through each step.

## Install

### Mac

1. **[Download Epilog](https://github.com/karavaldon/epilog/archive/refs/heads/main.zip)** and unzip it. Move the folder somewhere permanent, like your Documents folder, because Epilog runs from wherever the folder is.
2. Open the folder and double-click **Setup Epilog**.
3. macOS will block it the first time, because it's a script downloaded from the internet. To allow it:
   1. Close the warning.
   2. Open **System Settings → Privacy & Security**.
   3. Scroll to **Security**, find *"Setup Epilog.command" was blocked*, and click **Open Anyway**.
   4. Double-click **Setup Epilog** again and choose **Open Anyway**.

   You only need to do this once.
   > Prefer Terminal? `xattr -dr com.apple.quarantine /path/to/epilog-main` clears the block, then double-click as normal.
4. Setup opens in your web browser. Keep the small Terminal window that also appears open until you finish.

### Linux, or if you prefer the terminal

```sh
git clone https://github.com/karavaldon/epilog.git
cd epilog
./setup.sh
```

## Keeping it connected

Instagram's connections expire about every 60 days. Epilog warns you in your epilog two
weeks ahead, and emails you if it lapses. To renew it, open your Epilog folder and
double-click **Reconnect Instagram** — it opens setup at the one step that needs redoing
and takes about two minutes. Your Gmail, delivery time and account list are untouched.

> Terminal: `uv run epilog reconnect`

## What setup does

Setup is a page in your browser that talks only to Epilog on your own computer.

1. **Connect Instagram.** It explains how to make your account professional, link a Page, create a Meta app and generate a token, with links to each page. Then it checks the connection works.
2. **Connect Gmail.** You create an app password: a separate password just for Epilog, which you can revoke anytime. Epilog sends from your Gmail to yourself and reads your replies to its emails.
3. **Choose a delivery time.** It schedules your daily epilog, plus a check for your replies every 15 minutes.
4. **Pick accounts.** Paste handles and Epilog checks each one, showing which it can read and which are personal accounts. Or get a welcome email and add them by replying.
5. **Send your first epilog.** Optionally get the past week's posts right away.

You can stop and restart setup anytime; it remembers finished steps. If you prefer text, run `uv run epilog setup --terminal`.

## Using Epilog

**Adding and removing accounts:** reply to any Epilog email.

```
@yourfavoritebakery
a.local.gallery
remove @someone.else
```

One handle per line, with or without the @. Profile links work too, and so does `add @handle`. You'll get a reply confirming what changed.

**Renewing the Instagram connection:** Meta's connection lasts about 60 days. A week before it expires, your epilog will remind you. To renew, run setup again (double-click **Setup Epilog**). It takes about 2 minutes, because you only need a fresh token.

**Changing the delivery time:** run setup again.

**Other commands.** Run these from the Epilog folder in Terminal:

| Command | What it does |
|---|---|
| `uv run epilog status` | Shows what's connected and scheduled |
| `uv run epilog check` | Shows which of your accounts Instagram's API can read |
| `uv run epilog run --dry-run` | Builds today's epilog as a web page, without sending it |
| `uv run epilog demo` | Previews the email design with sample posts |
| `uv run epilog run --rebuild` | Re-sends your last epilog from cache, without asking Instagram again |
| `uv run epilog update` | Installs the newest release, keeping your settings and schedule |
| `uv run epilog schedule uninstall` | Stops the daily email |

## Privacy

Everything runs on your computer. Your Instagram token and Gmail app password are stored in a `.env` file in the Epilog folder, readable only by your user account. Epilog only talks to Instagram's API, the image links Instagram returns, and your Gmail. There's no server, no analytics and no account with anyone else. The one exception is opt-in: the last setup screen has a "Say hi" button that, if you press it, emails the maker your address so they know someone's using it. Nothing is sent unless you press it.

## Troubleshooting

- **`uv: command not found`.** Quit Terminal and open it again — the installer
  adds `uv` to new windows only. Or skip it: Epilog keeps its own Python in the
  folder, so `.venv/bin/python -m epilog status` works in place of any
  `uv run epilog …` command.
- **"Gmail didn't accept that address and app password".** App passwords only work for the Google account that created them. Check which account you were signed in as, then create a fresh one.
- **"No Facebook Page with a linked Instagram account was found".** Make sure your Instagram is a Business or Creator account and is linked to a Facebook Page, and that you selected that Page when generating the token.
- **Your epilog didn't arrive.** Your computer may have been asleep or off at delivery time; it'll send when it wakes. Logs are in the `logs` folder, and `uv run epilog status` shows the last send.
- **An account shows as "not available".** It's a personal account, or the username has changed.
- **Windows** isn't supported yet.

## Uninstalling

1. Run `uv run epilog schedule uninstall`, then delete the Epilog folder.
2. Revoke the app password at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
3. Optionally, delete the Meta app at [developers.facebook.com/apps](https://developers.facebook.com/apps).

## License

MIT. See [LICENSE](LICENSE).
