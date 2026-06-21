# Secure File Statement Delivery

A FastAPI service that stores customer account statements as PDF files and provides secure, time-limited download links.

## Features

- **Upload** PDF statements with customer and date metadata
- **Generate** time-limited download URLs 
- **Download** statements via secure tokens 
- **List** all statements for a given customer
- SQLite database for metadata storage
- PDF files stored on disk via Docker volume
- API key authentication for admin endpoints
- Directory traversal protection

## Quick Start

### Run with Docker Compose

```bash
docker compose up --build
```
The API is available at `http://localhost:9000`.

and the interactive API docs via swagger: `http://localhost:9000/docs`

## API Endpoints

All endpoints except `/download/{token}` and `/health` require the `X-API-Key` header.

## Authorization
At the top right of the page, click the green "Authorize" button (it has a lock icon)
  - In the popup, type "demo-api-key" in the Value field
  - Click Authorize, then Close

![img.png](img.png)

## Upload a Statement (This would be from the admin side)
### NB: this could be automated and auto-generated 
 - Expand POST /upload
  - Click Try it out
  - Fill in:
    - customer_id: customer123
    - statement_date: 2026-06-21
    - file: click Choose File and select a PDF
  - Click Execute
  - Copy the "id" from the response (e.g.
  46de8e69f63a4b59b7fc90170e2ca64c)
![img_1.png](img_1.png)
![img_2.png](img_2.png)

## Generate a download link
  - Expand POST /generate-link
  - Click Try it out
  - In the request body, replace the default with:
  - 
  {
    "customer_id": "customer123",
    "statement_id": "46de8e69f63a4b59b7fc90170e2ca64c"
  }
  - use the actual id you copied from step 2
  - Click Execute
  - Copy the "download_url" from the response
![img_3.png](img_3.png)
![img_4.png](img_4.png)

## Download statement
Paste the download_url into your browser address bar — the PDF
  will download
NB: the statements have a 5 minutes expiry and this can be changed in the config.

or we can take the token from the link and paste it on the GET/download , it will generate a link to download the file.
![img_5.png](img_5.png)

and if the 5 minutes has passed the link will expire 
![img_6.png](img_6.png)

## Additional capabilities
## Security

- **Signed tokens**: Download URLs use signed JWTs with expiration
- **Time-limited access**: Tokens expire after the configured period (default 5 min)
- **Directory traversal prevention**: File paths are resolved and validated against the storage root
- **UUID filenames**: Uploaded files are stored with random UUIDs, original filenames are only in metadata
- **API key gating**: Upload and link generation endpoints require authentication





