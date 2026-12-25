# Hosting on Vercel

Each demo gets a live link like `rosas-bakery-austin.vercel.app`. **Vercel's free Hobby plan is for personal, non-commercial use only**, and selling websites is commercial, so use a paid plan (Pro) for the agency. The built page is one plain HTML file, so any static host whose terms allow commercial use works too.

## One-time setup
1. Create accounts at **github.com** and **vercel.com** ("Continue with GitHub").
2. Create a GitHub repo `client-sites` (private is fine) and install the Vercel GitHub app on it when Vercel asks.
3. Optional but fastest: connect the **Vercel connector** in Claude's connector settings so Claude can deploy for you.

Repo layout:
```
client-sites/
  sites/
    rosas-bakery-austin.json        # content
    rosas-bakery-austin/index.html  # built page
```

## Deploy a site: pick the first that works

### A. Vercel connector (Claude does it)
1. Commit and push the built `sites/<slug>/index.html` to GitHub.
2. Call the Vercel `create_deployment` tool with:
   - `name`: the slug (becomes `<slug>.vercel.app` if free)
   - `target`: `production`
   - `gitSource`: `{type: "github", org: <github user>, repo: "client-sites", ref: <branch>, sha: <commit>}`
   - `projectSettings`: `{framework: null, rootDirectory: "sites/<slug>", buildCommand: null, outputDirectory: null, installCommand: null}`
   - `skipAutoDetectionConfirmation: "1"`
3. Wait ~20 seconds, then open `https://<slug>.vercel.app` and check it loads (status 200). If the name was taken, Vercel gives a different domain: read it from the deployment's aliases.
4. Later edits: push the change; the project redeploys automatically.

If the GitHub repo isn't linked to Vercel, the tool can also upload the file directly (`files: [{file: "index.html", data: <html>}]`). That's fine for one page but bulky.

### B. Vercel dashboard (owner clicks)
Add New → Project → Import `client-sites` → Project name = slug → Root Directory = `sites/<slug>` → Framework = Other → Deploy.

### C. Vercel CLI
```bash
cd sites/<slug> && npx vercel deploy --prod --yes --name <slug>
```

## Deployment Protection
New Vercel projects sometimes require a Vercel login to view preview URLs. The `<slug>.vercel.app` production domain is public; send that one. If a prospect sees a Vercel login page, turn off Vercel Authentication under Project → Settings → Deployment Protection.

## Connecting the client's domain (after the sale)
1. Project → Settings → Domains → add `theirbusiness.com` and `www.theirbusiness.com`.
2. Add the DNS records Vercel shows at the registrar (usually an A record for the root, CNAME for www).
3. HTTPS is automatic once DNS updates.
4. Register the domain in the **client's** name.

The $40/month care plan covers keeping the site hosted, updated and small edits. State clearly in the agreement who owns the Vercel project and what happens if they cancel.
