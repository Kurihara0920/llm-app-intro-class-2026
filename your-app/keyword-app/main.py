"""キーワード検索アプリ（Janome + LLM）＋ 学習進捗アプリ（SQLite + Function Calling）。

実行: python init_db.py → python main.py
ブラウザ: ポート8001番
"""
import json
import os
import sqlite3
from pathlib import Path
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from openai import APIError, APITimeoutError, RateLimitError
from search import extract_words, search_documents
from llm import ask_with_documents
from progress_db import init_db, get_tasks
from progress_llm import ask_with_tools

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / 'documents.db'
PROGRESS_DB = BASE_DIR / 'progress.db'
MODEL = os.getenv('OPENAI_MODEL', 'gpt-6-luna')
TOP_K = 3


def load_documents(database):
    if not database.exists():
        raise SystemExit(f'{database.name} がありません。先に python init_db.py を実行してください。')
    conn = sqlite3.connect(database)
    cursor = conn.cursor()
    cursor.execute('SELECT id, source, slide, title, heading, body, words FROM documents ORDER BY id')
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            'id': row[0],
            'source': row[1],
            'slide': row[2],
            'title': row[3],
            'heading': row[4],
            'body': row[5],
            'words': json.loads(row[6]),
        }
        for row in rows
    ]


documents = load_documents(DATABASE)
init_db(PROGRESS_DB)

app = FastAPI(title='キーワード検索＋学習進捗アプリ')


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.post('/api/ask')
def ask(request: Question):
    question = request.question.strip()
    if question == '':
        raise HTTPException(status_code=422, detail='質問を入力してください。')

    keywords = extract_words(question)
    if not keywords:
        raise HTTPException(status_code=400, detail='質問から検索語を取り出せませんでした。名詞を含めて質問してください。')

    found = search_documents(keywords, documents, TOP_K)
    if not found:
        result = {
            'answer': '関係する資料が見つかりませんでした。言葉を変えて質問してください。',
            'input_tokens': 0,
            'output_tokens': 0,
        }
    else:
        try:
            result = ask_with_documents(question, found, MODEL)
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error))
        except APITimeoutError:
            raise HTTPException(status_code=504, detail='APIの応答が遅れています。時間をおいて試してください。')
        except RateLimitError:
            raise HTTPException(status_code=429, detail='APIの利用制限です。利用枠を確認してください。')
        except APIError:
            raise HTTPException(status_code=502, detail='API呼び出しに失敗しました。キー・モデル・利用枠を確認してください。')

    result['keywords'] = keywords
    result['sources'] = found
    return result


@app.get('/api/progress/tasks')
def progress_tasks(status: str = 'all'):
    try:
        return {'tasks': get_tasks(PROGRESS_DB, status)}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post('/api/progress/ask')
def progress_ask(request: Question):
    question = request.question.strip()
    if question == '':
        raise HTTPException(status_code=422, detail='質問を入力してください。')

    try:
        return ask_with_tools(question, MODEL, PROGRESS_DB)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except APITimeoutError:
        raise HTTPException(status_code=504, detail='APIの応答が遅れています。時間をおいて試してください。')
    except RateLimitError:
        raise HTTPException(status_code=429, detail='APIの利用制限です。利用枠を確認してください。')
    except APIError:
        raise HTTPException(status_code=502, detail='API呼び出しに失敗しました。キー・モデル・利用枠を確認してください。')


app.mount('/', StaticFiles(directory=BASE_DIR / 'static', html=True), name='static')

if __name__ == '__main__':
    uvicorn.run(app, host='0.0.0.0', port=8001)
