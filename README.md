# Django Image Upload

A full stack app where people create an account, sign in and upload images that only they can see.

**[Live demo](https://cosmel-django-images.vercel.app)**

- **Backend:** Django, GraphQL (Graphene) and JSON Web Tokens
- **Frontend:** React and Apollo Client
- **Database:** PostgreSQL (SQLite when you run it locally without `DATABASE_URL`)
- **Images:** Vercel Blob, AWS S3 or a local folder

## Run it locally

You need [uv](https://docs.astral.sh/uv/) and Node.js.

```bash
echo "DEBUG=True" > .env
uv sync
uv run manage.py migrate
uv run manage.py runserver
```

In a second terminal:

```bash
cd frontend
npm install
npm start
```

Open http://localhost:3000. The GraphQL explorer is at http://127.0.0.1:8000/graphql/.

## Tests

```bash
uv run manage.py test
cd frontend && npm test
```

## Settings

| Variable | Use |
| --- | --- |
| `SECRET_KEY` | Required online. A long random text. |
| `DEBUG` | `True` only on your computer. |
| `DATABASE_URL` | PostgreSQL address. |
| `BLOB_STORE_ID` | Set by Vercel when a private Blob store is connected. |
| `AWS_STORAGE_BUCKET_NAME`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_REGION_NAME` | Optional. Use AWS S3 for the images. |

## Deploy on Vercel

`vercel.json` runs the frontend and the backend as two services at one address. Connect a PostgreSQL database and a private Blob store to the project, and set `SECRET_KEY`. Each deployment updates the database tables.
