# CAMPUS EVENT

Système d'information de gestion des événements universitaires : API REST Flask + frontend HTML/JavaScript (fetch).

## Structure

```
CAMPUS_EVENT/
├── app.py        # API Flask (données en listes Python)
├── index.html    # Frontend (servi par Flask sur /)
├── README.md
└── rapport.pdf
```

## Installation

Prérequis : Python 3.8+

```bash
pip install flask
```

## Lancer l'application

```bash
python app.py
```

Le serveur démarre sur : **http://127.0.0.1:5000**

- Frontend : ouvrir **http://127.0.0.1:5000/** dans le navigateur (la page est servie par Flask, ne pas ouvrir `index.html` en double-cliquant dessus).
- API : http://127.0.0.1:5000/events, /students, /registrations…

Remarque : les données sont stockées en mémoire. Elles sont réinitialisées à chaque redémarrage du serveur.

## Endpoints

| Méthode | Endpoint | Description | Succès |
|---|---|---|---|
| GET | `/events` | Liste des événements | 200 |
| GET | `/events/<id>` | Détail d'un événement | 200 |
| POST | `/events` | Créer un événement (bonus) | 201 |
| GET | `/students` | Liste des étudiants | 200 |
| GET | `/students/<id>` | Détail d'un étudiant (bonus) | 200 |
| POST | `/registrations` | Créer une inscription | 201 |
| GET | `/registrations` | Liste des inscriptions | 200 |
| GET | `/registrations/<id>` | Détail d'une inscription | 200 |
| PATCH | `/registrations/<id>` | Modifier le statut d'une inscription | 200 |
| GET | `/dashboard-admin` | Statistiques globales (bonus) | 200 |

### Codes d'erreur (règles métier)

| Cas | Code |
|---|---|
| Champs `student_id` / `event_id` absents ou non entiers | 400 |
| Statut invalide (PATCH) | 400 |
| Étudiant, événement ou inscription inexistant | 404 |
| Double inscription | 409 |
| Événement complet | 409 |

Statuts possibles d'une inscription : `pending` (initial), `accepted`, `rejected`, `waitlisted`.

## Exemples de requêtes

Lister les événements :
```bash
curl http://127.0.0.1:5000/events
```

Créer une inscription :
```bash
curl -X POST http://127.0.0.1:5000/registrations \
  -H "Content-Type: application/json" \
  -d '{"student_id": 3, "event_id": 2}'
```
Réponse (201) :
```json
{"id": 3, "student_id": 3, "event_id": 2, "status": "pending", "created_at": "2026-12-05T15:00:00"}
```

Accepter une inscription :
```bash
curl -X PATCH http://127.0.0.1:5000/registrations/2 \
  -H "Content-Type: application/json" \
  -d '{"status": "accepted"}'
```

Créer un événement :
```bash
curl -X POST http://127.0.0.1:5000/events \
  -H "Content-Type: application/json" \
  -d '{"title": "Hackathon", "date": "2027-01-20", "location": "Salle C101", "capacity": 40}'
```

## Fonctionnalités bonus réalisées

- Formulaire d'inscription dans le frontend (POST /registrations avec fetch).
- Affichage des messages de confirmation et des erreurs métier renvoyées par l'API (400, 404, 409).
- Dashboard administrateur : statistiques (taux de remplissage, places restantes, inscriptions par statut) et boutons Accepter / Refuser / Attente (PATCH).
- Gestion du statut `waitlisted` (liste d'attente).
- Mise à jour automatique des places disponibles lors d'une inscription ou d'un refus.
- Création d'événements (POST /events) et consultation d'un étudiant (GET /students/<id>).
- Mise en forme CSS.
