# SEO-processor

Python utility tool to improve and optimize OpenCart 1.5.6 database content using AI.

## Features

- Connect to OpenCart 1.5.6 MySQL database
- Retrieve product descriptions and content
- Optimize content for SEO using AI
- Update database with improved content

## Installation

1. Clone the repository:
```bash
git clone https://github.com/herbonatura/SEO-processor.git
cd SEO-processor
```

2. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials and AI API key
```

## Usage

```bash
python main.py
```

## Development

This project uses:
- **GitFlow** for branching strategy
- **Conventional Commits** for commit messages

### Workflow
- `main`: Production-ready code
- `develop`: Integration branch
- `feature/*`: New features
- `hotfix/*`: Urgent fixes

## License

MIT
