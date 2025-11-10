# SEO-processor - GitHub Copilot Instructions

## Project Overview
SEO-processor is a Python utility tool designed to improve and optimize OpenCart 1.5.6 database content using AI.

## Core Functionality
1. Connect to MySQL database (OpenCart 1.5.6 schema)
2. Retrieve product descriptions and content
3. Optimize content for SEO using AI (GitHub Copilot)
4. Update database with improved content

## Project Philosophy
- **Simple and practical**: No over-engineering or complex architectures
- **Utility-focused**: Direct database operations and AI enhancements
- **Straightforward**: Keep code simple and maintainable
- **Manual review**: Human oversight of all SEO changes before applying

## Technology Stack
- **Language**: Python 3.x
- **Database**: MySQL (OpenCart 1.5.6 schema) at herbonatura.es
- **AI Integration**: GitHub Copilot for content optimization
- **Workflow**: GitFlow branching strategy
- **Commits**: Conventional Commits format

## Workflow: Markdown-Based SEO Optimization

### 1. Extraction Phase
```bash
python scripts/extract_products.py
```
- Connects to OpenCart database
- Extracts product descriptions from `product_description` table
- Converts HTML content to Markdown for easier editing
- Saves individual files per product in `scripts/data/products/`
- Files are named: `{product_id}-{slugified-name}.md`
- If a product is extracted again, the file is **overwritten**

### 2. Optimization Phase (Manual with Copilot)
- Open individual product files in `scripts/data/products/`
- Use GitHub Copilot Chat to optimize content for SEO
- Edit Name, Description, Meta Title, Meta Description, Keywords, Tags
- **Language ID is hidden** in HTML comment at end of file (don't remove!)

### 3. Update Phase
```bash
# Dry run (preview changes)
python scripts/update_products.py

# Apply changes to database
python scripts/update_products.py --apply
```
- Reads all `.md` files from `scripts/data/products/`
- Converts Markdown → HTML for descriptions
- Updates `product_description` table in database

## File Structure

```
scripts/
├── data/
│   ├── products/          # Product markdown files (extracted)
│   │   ├── 50-product-name.md
│   │   └── ...
│   └── categories/        # Future: category files
├── extract_products.py    # Extract products from DB → Markdown
└── update_products.py     # Update DB from Markdown files
```

## Product Markdown Template

```markdown
# Product Name

> Edit the content below to optimize for SEO.
> After editing, run update_products.py to apply changes.

---

**Product ID:** 50

---

## Name
Product Name Here

## Description
Product description in Markdown (will be converted to HTML)

## Meta Title
SEO-optimized title (50-60 characters)

## Meta Description
SEO-optimized description (150-160 characters)

## Meta Keywords
keyword1, keyword2, keyword3

## Tags
tag1, tag2

<!-- language_id: 2 -->
```

**Important:** The HTML comment `<!-- language_id: X -->` is required for the update script. Do not remove it!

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

### SEO Optimization Guidelines
When optimizing product content:
1. **Product Name**: Clear, descriptive, includes main keyword
2. **Description**: Natural language, readable, includes keywords organically
3. **Meta Title**: 50-60 characters, compelling, includes main keyword
4. **Meta Description**: 150-160 characters, call-to-action, includes keywords
5. **Meta Keywords**: 5-10 relevant keywords, comma-separated
6. **Tags**: Product categories, brands, key features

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
- `product_description`: Product names and descriptions
- `product`: Main product data
- `category_description`: Category descriptions (future)
- `url_alias`: SEO URLs
- `product_to_category`: Product-category relationships

## Database Configuration
- **Host**: herbonatura.es
- **Database**: opencart_6
- **User**: herbo2017
- **Tables**: No prefix (direct table names)

## When Suggesting Code
- Keep functions small and focused
- Include error handling for database operations
- Add comments only when necessary
- Use environment variables for sensitive data (DB credentials in `.env`)
- Prefer standard library when possible
- Keep dependencies minimal

## SEO Chat Mode Usage
Use the custom "SEO" chat mode when optimizing product files:
1. Open a product markdown file from `scripts/data/products/`
2. Invoke SEO chat mode in Copilot Chat
3. The mode will analyze and optimize the content automatically
4. Review the suggestions and apply them
5. Run `update_products.py` to apply changes to database
