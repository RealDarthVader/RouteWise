# Vercel deployment

Use the repository root and the FastAPI framework preset. The hosted entry point is main.py. Python 3.13 and the root requirements file provide the runtime. No frontend build command or output directory override is needed.

1. Import RealDarthVader/RouteWise into [Vercel](https://vercel.com/new) with main as the production branch. Keep Git deployments enabled. Future pushes to main trigger a production build.
2. Optional for server-side history only. In Storage, connect a dedicated Neon Postgres database to the project. Configure the pooled DATABASE_URL for production through the integration. Keep credentials in Vercel. Use separate databases for previews or leave history disabled there.
3. Redeploy after environment changes. Confirm /api/health returns ok and /thapar/api/graph has hosted set to true.
4. Plan Main Entrance to Main Auditorium and check the approximate 300 m result. Save and reopen it in the same browser. Verify a private window cannot see it, then export the CSV and delete the test row.

The first history request creates routewise_visitor_routes in the connected database. Local SQLite rows remain on the local machine. Without DATABASE_URL, the web app stores up to 50 route plans per network in browser local storage and recalculates them on open. Clearing site data removes those plans. Server-side history endpoints return 503. CSV export remains available.

## Privacy and scope

Only when PostgreSQL is configured, the hosted app issues a random Secure, HttpOnly, SameSite=Strict cookie on first history use. The database stores a hash of the identifier. Access follows the cookie for up to a year. Anyone sharing that browser profile can see those trips. Clearing the cookie loses access without deleting database rows. History lists the latest 50 trips. Avoid sensitive route names. There are no accounts or recovery flow.

The public map renders the road graph in SVG. The original campus image stays out of the hosting bundle. The local server retains the illustrated view. Review the original artwork rights separately before redistributing the repository assets.

[FastAPI on Vercel](https://vercel.com/docs/frameworks/backend/fastapi) · [Neon integration](https://vercel.com/marketplace/neon)
