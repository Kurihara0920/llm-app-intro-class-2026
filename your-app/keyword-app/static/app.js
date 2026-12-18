const form = document.getElementById('question-form');
const questionInput = document.getElementById('question');
const button = document.getElementById('send-button');
const statusText = document.getElementById('status');
const answerArea = document.getElementById('answer');
const keywordsArea = document.getElementById('keywords');
const sourcesList = document.getElementById('sources');

const progressForm = document.getElementById('progress-form');
const progressInput = document.getElementById('progress-question');
const progressButton = document.getElementById('progress-send-button');
const progressReloadButton = document.getElementById('progress-reload-button');
const progressStatus = document.getElementById('progress-status');
const progressAnswer = document.getElementById('progress-answer');
const progressTasksList = document.getElementById('progress-tasks');

function showSources(sources) {
  sourcesList.replaceChildren();
  for (const source of sources) {
    const item = document.createElement('li');

    const title = document.createElement('strong');
    title.textContent = '[資料' + source.id + '] ' + source.title + ' / ' + source.heading;

    const body = document.createElement('p');
    body.textContent = source.body;

    const note = document.createElement('small');
    note.textContent = '原本: data/' + source.source + ' の' + source.slide + '枚目 / 一致した検索語の数: ' + source.score;

    item.appendChild(title);
    item.appendChild(body);
    item.appendChild(note);
    sourcesList.appendChild(item);
  }
}

function showTasks(tasks) {
  progressTasksList.replaceChildren();
  for (const t of tasks) {
    const item = document.createElement('li');
    item.textContent = (t.done ? '[完了] ' : '[未完了] ') + '#' + t.id + ' ' + t.task;
    progressTasksList.appendChild(item);
  }
}

async function loadTasks() {
  try {
    const res = await fetch('/api/progress/tasks?status=all');
    const data = await res.json();
    if (res.ok) {
      showTasks(data.tasks || []);
    }
  } catch (_) {
    // 初期表示時の失敗は無視
  }
}

async function askQuestion(event) {
  event.preventDefault();

  const question = questionInput.value.trim();
  if (question === '') {
    statusText.textContent = '質問を入力してください。';
    return;
  }

  button.disabled = true;
  statusText.textContent = '調べています…';
  answerArea.textContent = '';
  keywordsArea.textContent = '-';
  showSources([]);

  try {
    const response = await fetch('/api/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question: question})
    });
    const data = await response.json();

    if (!response.ok) {
      let message = '入力内容を確認してください。';
      if (typeof data.detail === 'string') {
        message = data.detail;
      }
      throw new Error(message);
    }

    answerArea.textContent = data.answer;
    keywordsArea.textContent = data.keywords.join('、');
    showSources(data.sources);
    statusText.textContent = '完了（入力' + data.input_tokens + 'トークン・出力' + data.output_tokens + 'トークン）';
  } catch (error) {
    statusText.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

async function askProgress(event) {
  event.preventDefault();

  const question = progressInput.value.trim();
  if (question === '') {
    progressStatus.textContent = '入力してください。';
    return;
  }

  progressButton.disabled = true;
  progressStatus.textContent = '処理中…';
  progressAnswer.textContent = '';

  try {
    const response = await fetch('/api/progress/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({question: question})
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(typeof data.detail === 'string' ? data.detail : 'エラーが発生しました。');
    }

    progressAnswer.textContent = data.answer;
    progressStatus.textContent = '完了（入力' + data.input_tokens + '・出力' + data.output_tokens + '）';
    await loadTasks();
  } catch (error) {
    progressStatus.textContent = error.message;
  } finally {
    progressButton.disabled = false;
  }
}

form.addEventListener('submit', askQuestion);
progressForm.addEventListener('submit', askProgress);
progressReloadButton.addEventListener('click', loadTasks);
loadTasks();
