from flask import Flask, request, jsonify, send_from_directory
from src.domain import ИностранныйГражданин
from src.repository import РепозиторийАнкет, РепозиторийОписаний
from src.service import СервисКарты
from src.controller import КонтроллерАнкеты, КонтроллерКарты

app = Flask(__name__, static_folder="static")

# DI — вручную (для учебной работы достаточно)
реп_анкет = РепозиторийАнкет()
реп_описаний = РепозиторийОписаний()
сервис = СервисКарты(реп_описаний, реп_анкет)
контроллер_анкеты = КонтроллерАнкеты(реп_анкет)
контроллер_карты = КонтроллерКарты(сервис)

# Демо-гражданин (в реальной системе — авторизация)
гражданин = ИностранныйГражданин("DEMO-001")


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/anketa", methods=["GET"])
def get_anketa():
    return jsonify(контроллер_анкеты.открыть(гражданин))


@app.route("/api/anketa", methods=["POST"])
def post_anketa():
    данные = request.get_json()
    ok, msg = контроллер_анкеты.сохранить(гражданин, данные)
    return jsonify({"ok": ok, "message": msg}), (200 if ok else 400)


@app.route("/api/anketa/cancel", methods=["POST"])
def cancel_anketa():
    контроллер_анкеты.отменить(гражданин)
    return jsonify({"ok": True, "message": "Заполнение отменено"})


@app.route("/api/roadmap", methods=["GET"])
def get_roadmap():
    карта = контроллер_карты.получить(гражданин)
    if карта is None:
        return jsonify({
            "error": True,
            "message": "Пожалуйста, обратитесь в территориальное подразделение "
                       "МВД по вопросам миграции для получения индивидуальной консультации"
        }), 404
    return jsonify(карта.to_dict())


if __name__ == "__main__":
    app.run(debug=True, port=5000)