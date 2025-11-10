# SEO-processor - GitHub Copilot Instructions

## Project Overview
SEO-processor is a Python utility tool designed to improve and optimize OpenCart 1.5.6 database content using AI.

## Core Functionality
1. Connect to MySQL database (OpenCart 1.5.6 schema)
2. Retrieve product descriptions and content
3. Optimize content for SEO using AI
4. Update database with improved content

## Project Philosophy
- **Simple and practical**: No over-engineering or complex architectures
- **Utility-focused**: Direct database operations and AI enhancements
- **Straightforward**: Keep code simple and maintainable

## Technology Stack
- **Language**: Python 3.x
- **Database**: MySQL (OpenCart 1.5.6 schema)
- **AI Integration**: For content optimization
- **Workflow**: GitFlow branching strategy
- **Commits**: Conventional Commits format

## Development Guidelines

### Code Style
- Keep it simple and readable
- No unnecessary abstractions
- Focus on getting the job done efficiently
- Prefer clear variable names over clever code

### Database Operations
- Direct MySQL connections and queries
- Focus on OpenCart tables (product descriptions, meta, categories)
- Always use parameterized queries to prevent SQL injection
- Handle database connections properly (open/close)

### AI Integration
- Use AI for content improvement and SEO optimization
- Keep prompts focused and specific
- Process content in batches when possible

### Conventional Commits
Always use Conventional Commits format:
- `feat`: New features
- `fix`: Bug fixes
- `refactor`: Code refactoring
- `docs`: Documentation changes
- `chore`: Dependencies, config, etc.

Examples:
- `feat: add database connection module`
- `feat: implement product description optimizer`
- `fix: resolve MySQL connection timeout`
- `refactor: simplify SEO content processor`

### GitFlow
- `main`: Production-ready code
- `develop`: Integration branch
- `feature/*`: New features
- `hotfix/*`: Urgent fixes

## Key OpenCart 1.5.6 Tables
- `oc_product_description`: Product names and descriptions
- `oc_product`: Main product data
- `oc_category_description`: Category descriptions
- `oc_url_alias`: SEO URLs
- `oc_product_to_category`: Product-category relationships

## Typical Workflow Example
```python
# 1. Connect to database
# 2. SELECT descriptions FROM oc_product_description
# 3. Process with AI for SEO optimization
# 4. UPDATE oc_product_description SET description = optimized_content
# 5. Close connection
```

## When Suggesting Code
- Keep functions small and focused
- Include error handling for database operations
- Add comments only when necessary
- Suggest environment variables for sensitive data (DB credentials)
- Prefer standard library when possible
- Keep dependencies minimal
