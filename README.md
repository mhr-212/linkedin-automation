# LinkedIn Automation Bot 🤖

Automate your LinkedIn posting schedule with Django and GitHub Actions. Create posts in advance, schedule them, and let the system post automatically.

## ✨ Features

- 🔐 **OAuth 2.0 Authentication** - Secure LinkedIn API integration
- 📅 **Post Scheduling** - Schedule posts for future dates/times
- 🎯 **Admin Panel** - Easy-to-use Django admin interface
- 🤖 **GitHub Actions** - Free automated posting in the cloud
- 📊 **Status Tracking** - Monitor posted, scheduled, and failed posts
- 🔄 **Token Refresh** - Automatic access token renewal

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- LinkedIn Developer Account
- GitHub Account (for automation)

### 1. Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/linkedin-automation.git
cd linkedin-automation
```

### 2. Create LinkedIn Developer App

1. Go to [LinkedIn Developers](https://www.linkedin.com/developers/apps)
2. Create a new app
3. Get your **Client ID** and **Client Secret**
4. Add redirect URI: `http://localhost:8001/auth/callback`
5. Request these products:
   - "Sign In with LinkedIn using OpenID Connect"
   - "Share on LinkedIn"

### 3. Set Up Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```env
LINKEDIN_CLIENT_ID=your_client_id_here
LINKEDIN_CLIENT_SECRET=your_client_secret_here
SECRET_KEY=your-secret-key-here
```

### 5. Initialize Database

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Authenticate with LinkedIn

Terminal 1 - Start server:
```bash
python manage.py runserver 8001
```

Terminal 2 - Authenticate:
```bash
python manage.py authenticate
```

Follow the prompts to authorize the app. Your tokens will be saved automatically.

### 7. Create Posts

1. Visit http://localhost:8001/admin
2. Login with your superuser credentials
3. Go to "LinkedIn Posts" → "Add Post"
4. Fill in:
   - **Title**: Internal reference
   - **Content**: Your LinkedIn post text
   - **Scheduled Time**: When to publish
   - **Status**: Select "Scheduled"
5. Save

### 8. Post Manually

```bash
# See what will be posted (dry run)
python manage.py post_scheduled --dry-run

# Actually post to LinkedIn
python manage.py post_scheduled
```

## 🤖 GitHub Actions (Optional)

For fully automated posting:

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/linkedin-automation.git
git push -u origin main
```

### 2. Add GitHub Secrets

Go to: Repository → Settings → Secrets → Actions

Add these secrets:
- `LINKEDIN_CLIENT_ID`
- `LINKEDIN_CLIENT_SECRET`
- `LINKEDIN_ACCESS_TOKEN`
- `LINKEDIN_REFRESH_TOKEN`
- `DJANGO_SECRET_KEY`

### 3. Configure Schedule

Edit `.github/workflows/post_scheduler.yml`:

```yaml
schedule:
  - cron: '0 9 * * *'  # Daily at 9 AM UTC
```

Use [crontab.guru](https://crontab.guru) for custom schedules.

### 4. You're Done!

Posts will now publish automatically on schedule! 🎉

## 📁 Project Structure

```
linkedin-automation/
├── linkedin_bot/          # Django project
│   ├── settings.py       # Configuration
│   └── urls.py           # URL routing
├── posts/                # Main app
│   ├── models.py         # Post model
│   ├── admin.py          # Admin interface
│   ├── linkedin_client.py # LinkedIn API client
│   ├── managers.py       # Post manager
│   └── management/       # Custom commands
│       └── commands/
│           ├── authenticate.py
│           ├── test_auth.py
│           └── post_scheduled.py
├── .github/workflows/    # GitHub Actions
│   └── post_scheduler.yml
├── requirements.txt      # Python dependencies
├── .env.example         # Environment template
└── manage.py            # Django CLI
```

## 🔧 Commands

```bash
# Start admin panel
python manage.py runserver 8001

# Authenticate with LinkedIn
python manage.py authenticate

# Test authentication
python manage.py test_auth

# Post scheduled content
python manage.py post_scheduled

# Dry run (preview)
python manage.py post_scheduled --dry-run
```

## 📝 Usage

### Daily Workflow (Manual)

1. Create posts in admin panel
2. Set status to "Scheduled"
3. Run `python manage.py post_scheduled` when ready

### Daily Workflow (Automated with GitHub Actions)

1. Create posts in admin panel
2. Push database to GitHub:
   ```bash
   git add db.sqlite3
   git commit -m "Add new posts"
   git push
   ```
3. Relax! GitHub posts automatically on schedule

## 🛡️ Security

- ✅ Environment variables for secrets
- ✅ `.env` file git-ignored
- ✅ GitHub Secrets for automation
- ✅ OAuth 2.0 authentication
- ✅ CSRF protection enabled
- ✅ Access token auto-refresh

**Never commit:**
- `.env` file
- `db.sqlite3` (contains your posts)
- Any files with credentials

## 📊 Features Explained

### Post Statuses

- **Draft**: Not ready to publish
- **Scheduled**: Ready, will post when scheduled time arrives
- **Posted**: Successfully published to LinkedIn
- **Failed**: Posting failed (check error message in admin)

### Scheduling

- Posts are checked every time you run the command
- Only posts with `status="scheduled"` and `scheduled_time <= now` will post
- Past scheduled times will post immediately when the command runs
- Use GitHub Actions for automatic hourly/daily checks

### Admin Panel

- View all posts
- Filter by status
- See LinkedIn post IDs
- Check error messages
- Edit and reschedule posts

## 🔍 Troubleshooting

### "redirect_uri mismatch"
- Check `.env` has correct port (8001)
- Add `http://localhost:8001/auth/callback` to LinkedIn app
- Restart Django server after changing `.env`

### "Access token expired"
- Run `python manage.py authenticate` again
- Update `LINKEDIN_ACCESS_TOKEN` in GitHub Secrets

### "Share on LinkedIn" not approved
- Wait for LinkedIn approval (1-3 days)
- You can still authenticate while waiting
- Posting won't work until approved

### Posts not publishing
- Check status is "Scheduled" (not Draft)
- Check scheduled time is in the past
- Check authentication is valid: `python manage.py test_auth`

## 🎯 Best Practices

### Content
- Post 3-5 times per week (avoid daily spam)
- Use 3-5 relevant hashtags
- Keep posts concise (150-300 characters ideal)
- Mix content types: tips, stories, questions

### Scheduling
- Best times: Weekday mornings (8-10 AM), lunch (12-1 PM)
- Avoid weekends for professional content
- Schedule a week in advance

### Security
- Never share your `.env` file
- Rotate tokens every 60 days
- Use strong SECRET_KEY in production
- Keep repo private if it contains your database

## 📚 Documentation

- [Complete Setup Guide](docs/COMPLETE_GUIDE.md)
- [GitHub Actions Setup](docs/GITHUB_ACTIONS_SETUP.md)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
- [Code Review & Improvements](docs/CODE_REVIEW.md)

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - feel free to use for personal or commercial projects

## ⚠️ Disclaimer

This tool is for automating YOUR OWN LinkedIn posting. Do not:
- Use for spam
- Post on behalf of others without permission
- Violate LinkedIn's terms of service
- Use for automated engagement (likes, comments)

Use responsibly and ethically.

## 🙏 Acknowledgments

Built with:
- [Django](https://www.djangoproject.com/)
- [LinkedIn API](https://docs.microsoft.com/en-us/linkedin/)
- [GitHub Actions](https://github.com/features/actions)

## 📞 Support

- Issues: [GitHub Issues](https://github.com/YOUR_USERNAME/linkedin-automation/issues)
- Questions: Open a discussion
- Updates: Watch this repository

## 🌟 Star This Repository

If this project helped you, give it a ⭐! It helps others discover it.

---

**Made with ❤️ for personal branding automation**
