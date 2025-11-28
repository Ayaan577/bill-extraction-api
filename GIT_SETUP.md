# Git Setup and GitHub Upload Guide

## 📦 Preparing for GitHub

### Step 1: Initialize Git Repository

```bash
# Navigate to your project directory
cd c:\Users\Ayaan\Downloads\TRAINING_SAMPLES

# Initialize git repository
git init

# Check status
git status
```

### Step 2: Create .gitignore (Already Done)

The `.gitignore` file is already created and includes:
- `.env` (to keep your API key secret)
- Virtual environments
- Python cache files
- Temporary files

### Step 3: Stage and Commit Files

```bash
# Add all files (respecting .gitignore)
git add .

# Check what will be committed
git status

# Make your first commit
git commit -m "Initial commit: Bill extraction API for health insurance claims"

# Verify commit
git log --oneline
```

### Step 4: Create GitHub Repository

1. Go to [GitHub](https://github.com)
2. Click "+" in top right → "New repository"
3. Repository name: `bill-extraction-api` (or your choice)
4. Description: "Medical bill data extraction API for OPD/IPD health insurance claims processing"
5. **Keep it Public** (required for hackathon)
6. **DO NOT** initialize with README (we already have one)
7. Click "Create repository"

### Step 5: Connect Local Repo to GitHub

GitHub will show you commands. Use these:

```bash
# Add remote origin
git remote add origin https://github.com/YOUR_USERNAME/bill-extraction-api.git

# Verify remote
git remote -v

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

### Step 6: Verify Upload

1. Refresh your GitHub repository page
2. You should see all your files
3. Verify `.env` is NOT there (should be ignored)
4. Check that README.md displays nicely

## 🔒 Security Checklist

Before pushing to GitHub, verify:

- [ ] `.env` file is in `.gitignore`
- [ ] `.env` is NOT staged (`git status` should not show it)
- [ ] No API keys in any committed files
- [ ] `.env.example` exists (without real keys)

**If you accidentally committed .env:**
```bash
# Remove from git (keeps local file)
git rm --cached .env

# Commit the removal
git commit -m "Remove .env from repository"

# Push
git push
```

## 📝 Good Commit Practices

### Making Changes and Committing

```bash
# Check what changed
git status
git diff

# Stage specific files
git add app.py services/extraction_service.py

# Or stage all changes
git add .

# Commit with meaningful message
git commit -m "Improve extraction accuracy with better prompts"

# Push to GitHub
git push
```

### Example Commit Messages

Good commit messages for this project:
- `Initial commit: Bill extraction API for health insurance claims`
- `Add OCR service with Gemini Vision API`
- `Implement extraction service with structured prompts`
- `Add deployment configurations for Render and Railway`
- `Improve prompt to avoid date/ID interpretation errors`
- `Add comprehensive documentation and setup guides`
- `Fix PDF processing with proper Poppler integration`
- `Update README with deployment instructions`

## 🌿 Branching Strategy (Optional)

For better organization:

```bash
# Create development branch
git checkout -b development

# Make changes and commit
git add .
git commit -m "Feature: Add better error handling"

# Push development branch
git push -u origin development

# Switch back to main
git checkout main

# Merge development into main
git merge development

# Push main
git push
```

## 📊 Maintaining Good Git History

The hackathon evaluates **relevant git commit history**:

### Do's ✅
- Make commits as you build features
- Write clear commit messages
- Commit logical units of work
- Show progression of your solution

### Don'ts ❌
- Don't commit everything in one big commit
- Don't use generic messages like "update" or "fix"
- Don't commit sensitive data (.env files)
- Don't commit unused/test files

### Example Good History

```
* Fix PDF page classification logic
* Improve token tracking accuracy
* Add error handling for invalid documents
* Implement extraction service with LLM
* Add OCR service using Gemini Vision
* Create FastAPI application structure
* Initial commit: Project setup
```

## 🔄 Updating Your GitHub Repo

After making local changes:

```bash
# See what changed
git status

# Stage changes
git add .

# Commit
git commit -m "Descriptive message about what you changed"

# Push to GitHub
git push
```

## 🚀 Before Final Submission

### Checklist

- [ ] All code committed and pushed
- [ ] `.env` not in repository
- [ ] README.md is complete and displays well
- [ ] No dummy/test files committed
- [ ] Git history shows meaningful commits
- [ ] Repository is public
- [ ] Repository URL is ready to submit

### Final Commands

```bash
# Check everything is pushed
git status

# View your commit history
git log --oneline --graph --all

# Verify remote URL
git remote -v

# Make sure you're on main branch
git branch
```

## 📋 Repository URL Format

Your GitHub repository URL will be:
```
https://github.com/YOUR_USERNAME/bill-extraction-api
```

This is what you'll submit to the hackathon.

## 🐛 Common Git Issues

### Issue: "fatal: remote origin already exists"
```bash
# Remove existing remote
git remote remove origin

# Add new remote
git remote add origin https://github.com/YOUR_USERNAME/bill-extraction-api.git
```

### Issue: "Permission denied (publickey)"
```bash
# Use HTTPS instead of SSH
git remote set-url origin https://github.com/YOUR_USERNAME/bill-extraction-api.git
```

### Issue: "Updates were rejected"
```bash
# Pull first, then push
git pull origin main --allow-unrelated-histories
git push origin main
```

### Issue: Accidentally committed sensitive data
```bash
# Remove file from git history (use carefully!)
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# Force push (warning: rewrites history)
git push origin --force --all
```

## 💡 Pro Tips

1. **Commit Often**: Make commits after each feature/fix
2. **Test Before Commit**: Ensure code works before committing
3. **Pull Before Push**: If working from multiple locations
4. **Meaningful Messages**: Describe WHAT and WHY, not just "update"
5. **Keep .env Safe**: Double-check it's never committed

## 🎯 Ready to Submit

Once your code is on GitHub:
1. ✅ Repository is public
2. ✅ Good commit history visible
3. ✅ README.md displays properly
4. ✅ No sensitive data committed
5. ✅ Code is organized and clean

Your GitHub URL is ready for submission! 🎉

## 📞 Need Help?

- GitHub Docs: https://docs.github.com
- Git Docs: https://git-scm.com/doc
- GitHub Desktop: https://desktop.github.com (GUI alternative)
