# Back-end-Development-Capstone

## Environment Setup

- Repository created from the provided template.
- Environment initialized using `bin/setup.sh`.
- Python version: 3.9.x
- Virtual environment: venv

## About

The main **Django** site of a band website ("Djirection"), built for the IBM Back-end Application Development
capstone. Anonymous visitors see the home page, the songs with their lyrics, and pictures from past concerts;
signed-in users see the concerts and can RSVP; the admin user manages the concerts.

Songs and pictures come from two Flask microservices built earlier in the capstone:

| Service | Repository | Deployed to |
|---|---|---|
| Get Songs (Flask + MongoDB) | [Back-End-Development-Songs](https://github.com/engomaressam/Back-End-Development-Songs) | Red Hat OpenShift |
| Get Pictures (Flask) | [Back-End-Development-Pictures](https://github.com/engomaressam/Back-End-Development-Pictures) | IBM Code Engine |

This application itself is containerized (`Dockerfile`) and deployed to Kubernetes (`deployment.yml`).

| Page | URL | What it shows |
|---|---|---|
| Home | `/` | the band |
| Songs | `/songs/` | song titles; a click opens the lyrics in a modal dialog |
| Photos | `/photos/` | pictures from past events |
| Sign up, log in, log out | `/signup/`, `/login/`, `/logout/` | Django's built-in `User` model |
| Concerts | `/concert/` | signed-in users only: every concert with the user's attendance |
| Concert detail | `/concert-detail/<id>` | RSVP (Attending, Not Attending) |
| Admin | `/admin/` | create, edit and delete concerts |

The service addresses are set in `concert/views.py` and can be overridden with the `SONGS_URL` and `PHOTO_URL`
environment variables.

## Run locally

```bash
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver          # http://localhost:8000
```

## Deploy

```bash
docker build . -t djangoserver
docker tag djangoserver us.icr.io/$MY_NAMESPACE/djangoserver:1
docker push us.icr.io/$MY_NAMESPACE/djangoserver:1
kubectl apply -f ./deployment.yml
```

At start-up the container's `entrypoint.sh` runs the migrations and creates the `admin` user.
