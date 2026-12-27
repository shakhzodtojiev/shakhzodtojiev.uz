# shakhzodtojiev.uz

The personal site of Shakhzod Tojiev: articles, news, projects, lessons, Rust exercises that run in the browser, quizzes with a ranking, guides to open source programs, open tasks for new contributors, a community section, member accounts and a contact form, in Uzbek and English. All content is managed in the admin panel.

Live at https://shakhzodtojiev.uz

| Part | Technology | Folder |
| --- | --- | --- |
| Site | Next.js 16, React 19, TypeScript, plain CSS | `src/` |
| API and admin panel | Django 6.1, Django REST Framework | `backend/` |
| Database | PostgreSQL 18 | Docker volume |
| Server | Docker Compose, nginx, Let's Encrypt | `docker-compose.yml`, `ops/` |

## Quick start

You need Docker. Copy the settings, fill in the two passwords, and start:

```sh
cp .env.example .env
docker compose up -d --build
docker compose exec django python manage.py createsuperuser
```

- Site: http://localhost:3100
- Admin panel: http://localhost:8100/admin/

The first start creates the tables and loads the first texts.

## Documentation

| Document | What it covers |
| --- | --- |
| [Architecture](docs/architecture.md) | How the parts fit together, what a request goes through, where things are in the code |
| [Features](docs/features.md) | Everything the site does, page by page |
| [Admin guide](docs/admin-guide.md) | Publishing, moderating comments, managing members |
| [Accounts and sign-in](docs/accounts.md) | Passwords, Google, Telegram, GitHub, email codes, sessions |
| [API reference](docs/api.md) | Every endpoint, its input, its answers and its limits |
| [Data model](docs/data-model.md) | Tables, their fields and the rules between them |
| [Security and privacy](docs/security.md) | What protects the site and what it stores about people |
| [Deployment and operations](docs/deployment.md) | First install, updates, rollback, backups, restore, settings |
| [Development](docs/development.md) | Working on the code, tests, translations, conventions |
| [Changelog](CHANGELOG.md) | What was built and when |

## Contributing

You can write a page about an open source program you use, report a mistake or change the code: see [Contributing](CONTRIBUTING.md). Uzbek and English are both fine.

## Languages

The code, comments and documentation are in English. The site is in Uzbek (the default) and English, and the admin panel is in Uzbek, so the texts people see on the pages stay in those languages.

## License

The code is under the [MIT License](LICENSE).

The license doesn't cover what makes this Shakhzod Tojiev's own site: his photo (`public/shakhzod.jpg`), the texts about him, including the ones in `backend/portfolio/migrations/`, and the articles, lessons and pictures published on the site, including the ones in `content/`. Pages written by readers belong to the people named on them. Replace them with your own if you build a site from this code.
