from flask import Flask, request, Response
import redis
import json
from datetime import datetime

app = Flask(__name__)

db = redis.Redis(host='redis_db', port=6379, db=0, decode_responses=True)


def make_json(data, status=200): #для красивого JSON вывода на русском с помощью utf-8
    return Response(
        json.dumps(data, ensure_ascii=False, indent=4),
        status=status,
        mimetype="application/json; charset=utf-8"
    )


@app.route('/')
def home():
    return make_json({
        'info': 'Мини-дневник на Flask + Redis',
        'endpoints': {
            'POST /write': 'сохранить заметку',
            'GET /all': 'показать все заметки',
            'DELETE /reset': 'стереть всё'
        }
    })


@app.route('/write', methods=['POST'])
def write_note():
    note = request.json
    if not note or 'name' not in note or 'message' not in note:
        return make_json({'error': 'Нужно указать name и message'}, status=400)

    record = {
        'name': note['name'],
        'message': note['message'],
        'when': datetime.now().strftime('%d.%m.%Y')
    }

    db.rpush('my_notes', json.dumps(record, ensure_ascii=False))
    return make_json({'saved': record})


@app.route('/all')
def show_notes():
    raw = db.lrange('my_notes', 0, -1)
    records = [json.loads(x) for x in raw]
    return make_json(records)


@app.route('/reset', methods=['DELETE'])
def reset_notes():
    db.delete('my_notes')
    return make_json({'status': 'done', 'cleared': True})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)


