# HTTP API Lister

Modern HTTP API management tool with CustomTkinter GUI.

## Features

- Collection management with global headers
- Endpoint CRUD operations
- Request body, headers, query parameters support
- cURL command generation
- JSON import/export
- Dark mode interface
- Copy to clipboard functionality

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Project Structure

```
.
├── core/
│   ├── __init__.py
│   └── collection.py
├── models/
│   ├── __init__.py
│   └── endpoint.py
├── utils/
│   ├── __init__.py
│   └── validators.py
├── gui/
│   ├── __init__.py
│   ├── main_window.py
│   ├── collection_frame.py
│   ├── endpoint_list_frame.py
│   ├── endpoint_detail_frame.py
│   └── add_endpoint_dialog.py
├── main.py
├── requirements.txt
└── README.md
```

## Architecture

- **core**: Business logic and data management
- **models**: Data structures and domain models
- **utils**: Validation and utility functions
- **gui**: CustomTkinter UI components

## Security

- Input sanitization on all user inputs
- URL validation with regex patterns
- JSON validation before parsing
- Maximum input length enforcement
