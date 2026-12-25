# Portfolio Website

Srijan Gupta's interactive 3D portfolio: a particle avatar breaks apart into cards for Documents, Projects, Specializations and Hackathons.

It is a static site (no build step). Files:

- `index.html` – the whole site (three.js is loaded from a CDN)
- `avatar.js` – the particle avatar
- `readmes.js` – project READMEs shown inside the site
- `SrijanGupta_Resume.pdf`, `TechMahindra_Recommendation.pdf`, `resume-page.png`, `letter-page.jpg` – documents
- `media/` – project demo videos and their cover images
- `certs/` – certificate PDFs and the page images shown for them

## Run locally

    python3 -m http.server 8000   # then open http://localhost:8000

## Deploy with AWS Amplify

Connect this repository, choose the branch, and tick "My app is a monorepo" with the app root `Portfolio Website`. There is nothing to build; Amplify serves the folder as is. Or zip the folder's contents and use "Deploy without Git".
