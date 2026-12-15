# Back-end-Development-Capstone

[![tests](https://github.com/engomaressam/Back-end-Development-Capstone/actions/workflows/tests.yml/badge.svg)](https://github.com/engomaressam/Back-end-Development-Capstone/actions/workflows/tests.yml)

The website of a fictional band, "Djirection", built from three services for the capstone of IBM's Back-End
Development Professional Certificate. This repository is the main site, in Django; the songs and the concert
pictures come from two Flask microservices, each in its own repository:

| Service | What it does | Deployed to (in the course lab) |
|---|---|---|
| **Main site** (this repository) | home page, songs, photos, sign-up and login, concerts with RSVP, admin | Kubernetes |
| [Get Songs](https://github.com/engomaressam/Back-End-Development-Songs) | song lyrics, Flask + MongoDB | Red Hat OpenShift |
| [Get Pictures](https://github.com/engomaressam/Back-End-Development-Pictures) | pictures of past concerts, Flask | IBM Code Engine |

The cloud deployments were removed when the course ended; `docker compose up --build` runs all three services on one
machine (below).

| Songs, with the lyrics in a modal | Concerts, signed in |
|---|---|
| ![The songs page with the lyrics of a song open in a modal dialog](docs/screenshots/songs-lyrics.png) | ![The concerts page for a signed-in user, with three concerts](docs/screenshots/concerts.png) |
| **Photos from past concerts** | **RSVP for a concert** |
| ![The photos page with cards for the pictures of past concerts](docs/screenshots/photos.png) | ![A concert's page with the RSVP choice](docs/screenshots/concert-rsvp.png) |

The screenshots are taken by the CI run from the site running under Docker Compose. The band, its songs (placeholder
lyrics) and its pictures (placeholder images) come with IBM's templates.

## Environment Setup

- Repository created from the provided template.
- Environment initialized using `bin/setup.sh`.
- Python version: 3.9.x
- Virtual environment: venv

## About

The main **Django** site of a band website ("Djirection"), built for the IBM Back-end Application Development
capstone. Anonymous visitors see the home page, the songs with their lyrics, and pictures from past concerts;
signed-in users see the concerts and can RSVP; the admin user manages the concerts.

| Page | URL | What it shows |
|---|---|---|
| Home | `/` | the band |
| Songs | `/songs/` | song titles; a click opens the lyrics in a modal dialog |
| Photos | `/photos/` | pictures from past events |
| Sign up, log in, log out | `/signup/`, `/login/`, `/logout/` | Django's built-in `User` model |
| Concerts | `/concert/` | signed-in users only: every concert with the user's attendance |
| Concert detail | `/concert-detail/<id>` | RSVP (Attending, Not Attending) |
| Admin | `/admin/` | create, edit and delete concerts |

The site reads the services' addresses from `SONGS_URL` and `PHOTO_URL` (default `http://localhost:8080` and
`http://localhost:3000`). If a service cannot be reached, its page says so instead of failing.

## Run the whole site with Docker Compose

```bash
docker compose up --build        # then open http://localhost:8000
```

Compose builds the Songs and Pictures services straight from their GitHub repositories, starts MongoDB for Songs,
and starts this site with three sample concerts and an `admin` user whose password is `admin` (a local demo only:
set `DJANGO_SUPERUSER_PASSWORD` and `DJANGO_SECRET_KEY`, and `DJANGO_DEBUG=0`, anywhere else).

## Run locally

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata sample_concerts      # optional: three sample concerts
python manage.py createsuperuser
python manage.py runserver                     # http://localhost:8000
```

The Songs and Photos pages need the two services; start them as their READMEs show, on ports 8080 and 3000.

## Tests

```bash
python manage.py test                          # 13 tests in concert/tests.py
```

They cover the pages, sign-up and login, the concerts list and RSVP, and the Songs and Photos pages with the services
replaced by stand-ins (including a service that is down). GitHub Actions runs them on Python 3.9 at each push, then
starts the whole site with Docker Compose, requests its pages through the real services and takes the screenshots
above (`.github/workflows/tests.yml`, `scripts/screenshots.py`).

## Deploy

```bash
docker build . -t djangoserver
docker tag djangoserver us.icr.io/$MY_NAMESPACE/djangoserver:1
docker push us.icr.io/$MY_NAMESPACE/djangoserver:1
envsubst < deployment.yml | kubectl apply -f -
```

At start-up the container's `entrypoint.sh` runs the migrations and creates the `admin` user. In the course the image
went to IBM Cloud Container Registry and ran on the lab's Kubernetes namespace; the Dockerfile gives the container's
root group the owner's rights on the app folder, because OpenShift runs containers as an arbitrary user in that group.

## License

The starter code comes from IBM Developer Skills Network's template for this capstone, which was published without a
licence, so this repository has none either. The two service repositories are Apache-2.0, as their templates are.
