# Push to GitHub

Your project is ready to push. Follow these steps:

## Option 1: Using GitHub CLI (Recommended)

GitHub CLI is installed. First authenticate, then create the repo:

```bash
# 1. Log in to GitHub (opens browser)
gh auth login

# 2. Create public repo and push (run from project directory)
gh repo create gamma-template-ppt --public --source=. --remote=origin --push
```

## Option 2: Using GitHub Website

1. **Create a new repository** at https://github.com/new
   - Repository name: `gamma-template-ppt` (or your preferred name)
   - Description: `AI-powered PowerPoint presentation generator`
   - Visibility: **Public**
   - **Do NOT** initialize with README, .gitignore, or license (we already have these)

2. **Push your code:**
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/gamma-template-ppt.git
   git push -u origin main
   ```
   Replace `YOUR_USERNAME` with your GitHub username.

## Verify

- `.env` is excluded (your API key won't be pushed)
- Generated files (*.pptx, *.json at root) are excluded
- Templates in `templates/` folder are included
