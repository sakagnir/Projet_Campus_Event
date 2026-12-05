from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=".")

# ==========================================
# DONNÉES EN MÉMOIRE (Listes Python)
# ==========================================
students = [
    {"id": 1, "first_name": "Alice", "last_name": "Martin", "email": "alice.martin@univ.fr", "program": "L3 Informatique"},
    {"id": 2, "first_name": "Yanis", "last_name": "Benali", "email": "yanis.benali@univ.fr", "program": "M1 MIAGE"},
    {"id": 3, "first_name": "Chloé", "last_name": "Dubois", "email": "chloe.dubois@univ.fr", "program": "L2 Économie"},
]

events = [
    {
        "id": 1,
        "title": "Forum Entreprises & Stages",
        "category": "Forum",
        "date": "2026-12-10",
        "location": "Hall Principal",
        "capacity": 50,
        "available_seats": 49,
        "organizer_id": 1,
    },
    {
        "id": 2,
        "title": "Conférence Intelligence Artificielle",
        "category": "Conférence",
        "date": "2026-12-15",
        "location": "Amphithéâtre A",
        "capacity": 30,
        "available_seats": 30,
        "organizer_id": 1,
    },
    {
        "id": 3,
        "title": "Atelier Python & API REST",
        "category": "Atelier",
        "date": "2026-12-18",
        "location": "Salle B204",
        "capacity": 1,
        "available_seats": 0,
        "organizer_id": 2,
    },
]

registrations = [
    {
        "id": 1,
        "student_id": 1,
        "event_id": 1,
        "status": "accepted",
        "created_at": "2026-12-01T10:00:00",
    },
    {
        "id": 2,
        "student_id": 2,
        "event_id": 3,
        "status": "pending",
        "created_at": "2026-12-01T10:15:00",
    },
]

VALID_STATUSES = {"pending", "accepted", "rejected", "waitlisted"}


def is_strict_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# ==========================================
# ROUTE FRONTEND (index.html)
# ==========================================
@app.route("/")
def serve_frontend():
    return send_from_directory(".", "index.html")


# ==========================================
# ENDPOINTS OBLIGATOIRES & DASHBOARD ADMIN
# ==========================================
@app.route("/events", methods=["GET"])
def get_events():
    return jsonify(events), 200


@app.route("/events/<int:event_id>", methods=["GET"])
def get_event(event_id):
    event = next((e for e in events if e["id"] == event_id), None)
    if not event:
        return jsonify({"error": "Événement introuvable"}), 404
    return jsonify(event), 200


@app.route("/events", methods=["POST"])
def create_event():
    data = request.get_json(silent=True) or {}
    required = ["title", "date", "location", "capacity"]
    missing = [f for f in required if not data.get(f) and data.get(f) != 0]
    if missing:
        return jsonify({"error": f"Champs obligatoires manquants : {', '.join(missing)}"}), 400

    if isinstance(data["capacity"], bool):
        return jsonify({"error": "La capacité doit être un entier positif"}), 400

    try:
        capacity = int(data["capacity"])
        if capacity <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "La capacité doit être un entier positif"}), 400

    new_id = max((e["id"] for e in events), default=0) + 1
    new_event = {
        "id": new_id,
        "title": data["title"],
        "category": data.get("category", "Événement"),
        "date": data["date"],
        "location": data["location"],
        "capacity": capacity,
        "available_seats": capacity,
        "organizer_id": data.get("organizer_id", 1),
    }
    events.append(new_event)
    return jsonify(new_event), 201


@app.route("/students", methods=["GET"])
def get_students():
    return jsonify(students), 200


@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        return jsonify({"error": "Étudiant introuvable"}), 404
    return jsonify(student), 200


@app.route("/registrations", methods=["GET"])
def get_registrations():
    enriched = []
    for r in registrations:
        student = next((s for s in students if s["id"] == r["student_id"]), None)
        event = next((e for e in events if e["id"] == r["event_id"]), None)
        item = dict(r)
        item["student_name"] = f"{student['first_name']} {student['last_name']}" if student else "Inconnu"
        item["event_title"] = event["title"] if event else "Inconnu"
        enriched.append(item)
    return jsonify(enriched), 200


@app.route("/registrations/<int:registration_id>", methods=["GET"])
def get_registration(registration_id):
    reg = next((r for r in registrations if r["id"] == registration_id), None)
    if not reg:
        return jsonify({"error": "Inscription introuvable"}), 404
    return jsonify(reg), 200


@app.route("/registrations", methods=["POST"])
def create_registration():
    data = request.get_json(silent=True)
    if not data or "student_id" not in data or "event_id" not in data:
        return jsonify({"error": "Les champs 'student_id' et 'event_id' sont obligatoires"}), 400

    student_id = data["student_id"]
    event_id = data["event_id"]

    if not is_strict_int(student_id) or not is_strict_int(event_id):
        return jsonify({"error": "'student_id' et 'event_id' doivent être des entiers"}), 400

    # Vérification de l'existence de l'étudiant (404)
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        return jsonify({"error": "Étudiant inexistant"}), 404

    # Vérification de l'existence de l'événement (404)
    event = next((e for e in events if e["id"] == event_id), None)
    if not event:
        return jsonify({"error": "Événement inexistant"}), 404

    # Vérification double inscription (409)
    duplicate = next(
        (
            r
            for r in registrations
            if r["student_id"] == student_id and r["event_id"] == event_id and r["status"] != "rejected"
        ),
        None,
    )
    if duplicate:
        return jsonify({"error": "Double inscription : cet étudiant est déjà inscrit à cet événement"}), 409

    # Vérification des places disponibles (409 si complet)
    if event["available_seats"] <= 0:
        return jsonify({"error": "Événement complet : aucune place disponible"}), 409

    # Création de l'inscription avec statut initial 'pending' (201)
    new_id = max((r["id"] for r in registrations), default=0) + 1
    new_reg = {
        "id": new_id,
        "student_id": student_id,
        "event_id": event_id,
        "status": "pending",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    registrations.append(new_reg)
    event["available_seats"] -= 1

    return jsonify(new_reg), 201


@app.route("/registrations/<int:registration_id>", methods=["PATCH"])
def update_registration_status(registration_id):
    reg = next((r for r in registrations if r["id"] == registration_id), None)
    if not reg:
        return jsonify({"error": "Inscription introuvable"}), 404

    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    if new_status not in VALID_STATUSES:
        return jsonify({"error": f"Statut invalide. Valeurs autorisées : {', '.join(sorted(VALID_STATUSES))}"}), 400

    old_status = reg["status"]
    event = next((e for e in events if e["id"] == reg["event_id"]), None)

    # Gestion cohérente des places disponibles (sans toucher aux places des inscriptions 'waitlisted')
    if event and old_status != new_status:
        if old_status != "rejected" and old_status != "waitlisted" and new_status == "rejected":
            event["available_seats"] = min(event["capacity"], event["available_seats"] + 1)
        elif old_status == "rejected" and new_status != "rejected" and new_status != "waitlisted":
            if event["available_seats"] <= 0:
                return jsonify({"error": "Impossible de réactiver : événement complet"}), 409
            event["available_seats"] -= 1

    reg["status"] = new_status
    return jsonify(reg), 200


@app.route("/dashboard-admin", methods=["GET"])
def get_dashboard_admin():
    total_capacity = sum(e["capacity"] for e in events)
    total_available = sum(e["available_seats"] for e in events)
    occupied = total_capacity - total_available
    fill_rate = round((occupied / total_capacity) * 100, 1) if total_capacity > 0 else 0

    status_counts = {
        "pending": sum(1 for r in registrations if r["status"] == "pending"),
        "accepted": sum(1 for r in registrations if r["status"] == "accepted"),
        "rejected": sum(1 for r in registrations if r["status"] == "rejected"),
        "waitlisted": sum(1 for r in registrations if r["status"] == "waitlisted"),
    }

    return jsonify({
        "total_events": len(events),
        "total_students": len(students),
        "total_registrations": len(registrations),
        "total_capacity": total_capacity,
        "total_available_seats": total_available,
        "fill_rate_percent": fill_rate,
        "registrations_by_status": status_counts,
    }), 200


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)