# Git Repository Setup Instructions

Your local Git repository has been initialized and all files have been committed. To push this repository to GitHub (or another Git hosting service), follow these steps:

## Step 1: Create a Remote Repository

1. Go to [GitHub.com](https://github.com) and log in to your account
2. Click the "+" icon in the top right corner and select "New repository"
3. Give your repository a name (e.g., "ball-tracking-system")
4. Choose if it should be Public or Private
5. **Important:** Do NOT initialize the repository with a README, .gitignore, or license
6. Click "Create repository"

## Step 2: Push Your Local Repository

After creating the remote repository, copy its URL and run these commands in your terminal:

```bash
# Set the remote origin (replace with your actual repository URL)
git remote set-url origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git

# Push your code to the remote repository
git push -u origin main
```

## Alternative Method

If you haven't set up the remote yet, you can add it with:

```bash
# Add the remote origin (replace with your actual repository URL)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git

# Push your code to the remote repository
git push -u origin main
```

## Verification

To verify that everything was pushed correctly, you can check the status:

```bash
git status
```

This should show that your working directory is clean and up-to-date with the remote repository.