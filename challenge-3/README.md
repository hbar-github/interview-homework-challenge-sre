# Challenge 3: Dockerize the HTTP server

`server.py` is a stdlib-only `http.server` on port 8080. It inspects the request headers directly
(`for h in self.headers: if h == 'Challenge' and self.headers[h] == 'orcrist.org'`) and returns
`200 Everything works!` only when that header is present with that exact value, else `404 Wrong header!`.

## Dockerfile

See [`Dockerfile`](./Dockerfile). Notes:
- `python:3.11-slim` — small base, matches `server.py`'s stdlib-only dependency footprint (no `pip install` needed at all).
- Runs as a non-root `appuser` (`-r` = system account, no login shell/home dir needed for a one-file server).
- `PYTHONDONTWRITEBYTECODE`/`PYTHONUNBUFFERED` keep the image free of stray `.pyc` files and make
  `docker logs` show output immediately instead of buffered.

## Build and run

```bash
docker build -t challenge3-server:solutions .
docker run -d -p 8080:8080 --name challenge3-server challenge3-server:solutions
```

## Test

```bash
curl -si -H "Challenge: orcrist.org" http://localhost:8080/
```
```
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.11.15
Date: Thu, 09 Jul 2026 08:08:54 GMT
Content-type: text/html

Everything works!
```

```bash
curl -si http://localhost:8080/
```
```
HTTP/1.0 404 Not Found
Server: SimpleHTTP/0.6 Python/3.11.15
Date: Thu, 09 Jul 2026 08:08:54 GMT
Content-type: text/html

Wrong header!
```

## Answer

`GET` with header `Challenge: orcrist.org` → `200 OK`, body `Everything works!`.
Without it (or with the wrong value) → `404 Not Found`, body `Wrong header!`.

## Clean up

```bash
docker stop challenge3-server && docker rm challenge3-server
```

## Registry push (not performed)

The image is used locally (and loaded into the `kind` cluster for challenge-5, see that README) rather
than pushed to a public registry — that would require a Docker Hub account/credentials scoped to this
solution, which is out of scope here.