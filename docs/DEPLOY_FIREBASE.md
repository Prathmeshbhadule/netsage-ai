# Deploy NetSage AI to Firebase Hosting (Get a Real URL)

`netsage_app.html` already works as a double-click file, but if you
want a real shareable link (like `https://your-project.web.app`) to
send to faculty, Firebase Hosting's free tier is the fastest way to
get one — no billing account required for this usage level.

## 1. Prerequisites

- A Google account (any Gmail works).
- Node.js installed (same one you used for `RUN_LOCALLY.md`). Check
  with:
  ```bash
  node --version
  ```

## 2. Install the Firebase CLI

```bash
npm install -g firebase-tools
```

## 3. Log in

```bash
firebase login
```
This opens a browser window — sign in with your Google account and
allow access.

## 4. Set up the hosting folder

Firebase Hosting serves a folder of static files. We just need
`netsage_app.html` renamed to `index.html` inside a `public/` folder.

```bash
cd netsage-ai
mkdir public
cp netsage_app.html public/index.html
```

## 5. Initialize Firebase in this project

```bash
firebase init hosting
```
Answer the prompts like this:
- **"Please select an option"** → *Create a new project* (or select an
  existing one if you already made one at console.firebase.google.com)
- **"What do you want to use as your public directory?"** → `public`
- **"Configure as a single-page app?"** → `Yes`
- **"Set up automatic builds with GitHub?"** → `No` (not needed)
- **"File public/index.html already exists. Overwrite?"** → `No`
  (keep the one you just copied in)

## 6. Deploy

```bash
firebase deploy --only hosting
```
When it finishes, it prints a **Hosting URL** — something like:
```
https://your-project-id.web.app
```
That's your real, shareable link.

## 7. Updating it later

Any time you regenerate the app (e.g. after adding more cases or
re-running the pipeline):
```bash
cd scripts
python3 build_webapp.py
cd ..
cp netsage_app.html public/index.html
firebase deploy --only hosting
```

## Notes

- This is entirely free at this scale — Firebase Hosting's free tier
  covers far more traffic than a faculty demo needs.
- The site is fully static (no backend/server), so it can't run the
  Python pipeline itself — it just displays the results you already
  generated. To refresh the data shown on the live site, regenerate
  `netsage_app.html` locally first, then redeploy as in step 7.
- If you'd rather not install anything, Firebase also supports
  drag-and-drop deploys from the console at
  https://console.firebase.google.com under Hosting — but the CLI
  method above is more reliable for repeat updates.
