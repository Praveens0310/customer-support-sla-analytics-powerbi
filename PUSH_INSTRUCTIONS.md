# How to push this repo to GitHub
#
# The repo is committed locally and ready to push. Pushing needs YOUR GitHub
# login — it cannot be done from here. Two options: the GitHub website
# (easiest, no terminal needed) or the command line.

## Option A — GitHub website (recommended, ~3 minutes)

1. Go to https://github.com/new and sign in as Praveens0310.
2. Repository name: `customer-support-sla-analytics-powerbi`
   Description: `Why SLA compliance collapses for Urgent tickets — Power BI dashboard with 26 DAX measures, star-schema data model, and a live Streamlit demo`
   Visibility: Public
   Do NOT tick "Add a README", ".gitignore" or "license" — the repo already has them.
3. Click "Create repository". GitHub shows a page with "push an existing
   repository from the command line". Copy the commands from there — they will
   look like the ones in Option B.
4. Run those commands in a terminal from this folder:
   `~/workspace/github-projects/customer-support-sla-analytics-powerbi`

## Option B — command line (after creating the empty repo on github.com)

```bash
cd ~/workspace/github-projects/customer-support-sla-analytics-powerbi
git remote add origin https://github.com/Praveens0310/customer-support-sla-analytics-powerbi.git
git branch -M main
git push -u origin main
```

GitHub will ask for your username and a Personal Access Token as the
password (GitHub no longer accepts your account password for pushing).
Create a token at https://github.com/settings/tokens → "Generate new token
(classic)" → tick the `repo` scope → copy the token and paste it when git
asks for the password. Or use GitHub CLI (`gh auth login`, then
`git push -u origin main`).

## After pushing

1. Deploy the live demo on Streamlit Community Cloud (free):
   https://share.streamlit.io → "New app" → pick this repo, branch `main`,
   main file `app.py` → Deploy. Copy the public app URL.
2. Paste that URL into the README where it says "Live demo:".
3. Commit and push the README change:
   ```bash
   git add README.md
   git commit -m "Add live demo URL"
   git push
   ```
4. Only then update the resume (DAX + Power BI become claimed skills, with
   this repo linked as the project).
