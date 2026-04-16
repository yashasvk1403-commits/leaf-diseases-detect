# 📝 Git Commands Guide - Project Cleanup

## 📊 Current Status

**Branch:** main  
**Changes:** Multiple files modified/deleted  
**Untracked Files:** CROP_RECOMMENDATION_EMAIL.md, app_venv/

---

## 🚀 Git Commands to Execute

### 1️⃣ STAGE ALL CHANGES
```bash
# Stage all deletions and modifications
git add -A

# Or stage specific items:
git add app_unified.py
git add requirements.txt
git add static/
git add templates/
```

### 2️⃣ COMMIT CHANGES
```bash
# Commit with message
git commit -m "Remove unwanted files and implement crop recommendation email feature

- Remove old documentation files (EMAIL_*.md, QUICK_REFERENCE.md, etc.)
- Remove old Leaf Disease/ folder
- Remove old venv/ and test files
- Add professional crop recommendation email with PDF
- Update app_unified.py with crop email feature
- Keep app_venv/ for production

Features added:
- Crop recommendation email generation
- Professional PDF format for crop recommendations
- Attractive email formatting with soil analysis"
```

### 3️⃣ VIEW STAGED CHANGES (Before commit)
```bash
git diff --staged
```

### 4️⃣ PULL LATEST FROM REMOTE (Before push)
```bash
# Fetch updates from remote
git fetch origin

# Pull changes from remote main branch
git pull origin main
```

### 5️⃣ PUSH CHANGES TO REMOTE
```bash
# Push to main branch
git push origin main

# Or push with tracking
git push -u origin main
```

### 6️⃣ VIEW COMMIT HISTORY
```bash
# View recent commits
git log --oneline -10

# View full commit details
git log -1 --stat
```

---

## 📋 COMPLETE WORKFLOW (Step by Step)

```bash
# Step 1: Check status
git status

# Step 2: Stage changes
git add -A

# Step 3: Review what will be committed
git diff --staged

# Step 4: Commit with descriptive message
git commit -m "Cleanup project: remove old files and add crop email feature"

# Step 5: Fetch latest from remote
git fetch origin

# Step 6: Pull latest (in case others pushed)
git pull origin main

# Step 7: Push your changes
git push origin main

# Step 8: Verify push was successful
git log --oneline -5
```

---

## ✅ FILES TO KEEP

✓ app_unified.py  
✓ app_venv/ (production virtual environment)  
✓ requirements.txt  
✓ static/  
✓ templates/  
✓ utils.py  
✓ .env  
✓ .gitignore  
✓ Crop_recommendation.csv  
✓ smart-agriculture.joblib  
✓ knn_model.joblib  
✓ CROP_RECOMMENDATION_EMAIL.md  
✓ README.md  
✓ START_HERE.md  
✓ PROJECT_SUMMARY.md  
✓ LICENSE  

---

## 🗑️ FILES REMOVED

❌ EMAIL_FLOW_DIAGRAM.md  
❌ EMAIL_SERVICE_USAGE_GUIDE.md  
❌ EMAIL_SETUP_COMPLETE.md  
❌ PROFESSIONAL_EMAIL_SERVICE.md  
❌ QUICK_REFERENCE.md  
❌ IMPLEMENTATION_SUMMARY.md  
❌ ERROR_ANALYSIS.md  
❌ FEATURES_UPDATE.md  
❌ FINAL_ANALYSIS.md  
❌ Leaf Disease/ (folder)  
❌ venv/ (old virtual environment)  
❌ knn-model.ipynb  
❌ Smart_Agriculture_System.ipynb  
❌ test_integrated.py  
❌ QUICK_START.sh  
❌ run.sh  
❌ run.bat  
❌ package.json  
❌ .env.example  

---

## 🔍 USEFUL GIT COMMANDS

### Check changes before committing:
```bash
git diff                    # See all unstaged changes
git diff --staged           # See staged changes
git status                  # Overall status
```

### Undo changes if needed:
```bash
git restore <filename>      # Undo changes to file
git restore --staged <file> # Unstage file
git reset --hard HEAD       # Reset everything
```

### View history:
```bash
git log                     # Full commit history
git log --oneline           # Short format
git show <commit-id>        # Show specific commit
```

### Manage branches:
```bash
git branch                  # List branches
git branch -a               # List all branches
git checkout -b <branch>    # Create new branch
git checkout <branch>       # Switch branch
```

---

## 📝 GIT IGNORE (Already configured)

Files that should be ignored in version control:
```
app_venv/          ← Keep locally, don't commit
__pycache__/       ← Python cache
*.pyc              ← Python bytecode
.env               ← Keep private
```

---

## 🚨 IMPORTANT NOTES

1. **Before pushing**, make sure:
   - ✓ All tests pass
   - ✓ app_unified.py runs without errors
   - ✓ Email features work properly

2. **Push only when:**
   - ✓ Code is tested and working
   - ✓ No merge conflicts
   - ✓ Documentation is updated

3. **If merge conflicts occur:**
   ```bash
   # Abort merge if needed
   git merge --abort
   
   # Or resolve conflicts manually, then:
   git add .
   git commit -m "Resolve merge conflicts"
   git push origin main
   ```

---

## 📦 PRODUCTION CHECKLIST

Before final push:
- [ ] app_unified.py runs without errors
- [ ] Email features tested and working
- [ ] All dependencies in requirements.txt
- [ ] .env configured with SMTP settings
- [ ] No sensitive data in code
- [ ] Documentation updated
- [ ] app_venv/ directory excluded from git
