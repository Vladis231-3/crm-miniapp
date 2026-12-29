'use strict';

const { spawn } = require('node:child_process');
const { randomUUID } = require('node:crypto');
const { readFileSync } = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const { createInterface } = require('node:readline');

function readBuild(directory) {
  const name = path.join(directory, '_internal', 'desktop-build.json');
  const meta = JSON.parse(readFileSync(name, 'utf8'));
  if (!meta.version || !meta.commit || !meta.build) throw new Error('Нет версии сервера. Пересоберите CRM.');
  return meta;
}

function health(port) {
  return new Promise((resolve, reject) => {
    const req = http.get({ host: '127.0.0.1', port, path: '/api/desktop/health', agent: false }, res => {
      let body = '';
      res.setEncoding('utf8');
      res.on('data', chunk => {
        body += chunk;
        if (body.length > 4096) res.destroy(new Error('Ответ сервера слишком велик.'));
      });
      res.on('error', reject);
      res.on('end', () => {
        try {
          resolve(res.statusCode === 200 ? JSON.parse(body) : null);
        } catch {
          resolve(null);
        }
      });
    });
    req.setTimeout(1500, () => req.destroy(new Error('Сервер не ответил.')));
    req.on('error', reject);
  });
}

function startBackend({ executable, directory, env, build, onExit, timeout = 90000, launch = spawn }) {
  const instance = randomUUID();
  const child = launch(executable, [], {
    cwd: directory, windowsHide: true, stdio: ['pipe', 'pipe', 'pipe'],
    env: { ...env, ATMOSFERA_CHILD: '1', ATMOSFERA_INSTANCE: instance, PYTHONUTF8: '1' },
  });
  let stopping = false;
  let closed = false;
  let started = false;
  let deadline;
  let retry;
  let port;
  let resolveClosed;
  const exited = new Promise(resolve => { resolveClosed = resolve; });

  const ready = new Promise((resolve, reject) => {
    function fail(error) {
      clearTimeout(deadline);
      clearTimeout(retry);
      if (!started && !stopping) reject(error);
    }

    async function check() {
      if (closed || stopping) return;
      let info;
      try {
        info = await health(port);
      } catch {
        if (!closed && !stopping) retry = setTimeout(check, 250);
        return;
      }
      if (closed || stopping) return;
      if (info?.message !== 'ok' || info.instance !== instance || info.port !== port ||
          info.build !== build.build || info.version !== build.version || info.commit !== build.commit) {
        fail(new Error('Ответил другой сервер. Проверьте API_PORT и комплектность сборки.'));
        return;
      }
      clearTimeout(deadline);
      started = true;
      resolve(port);
    }

    deadline = setTimeout(() => fail(new Error('Сервер CRM не успел запуститься. Проверьте подключение к базе.')), timeout);
    child.once('error', err => fail(new Error(`Не удалось запустить сервер CRM (${err.code || err.message}).`)));
    child.stdin.on('error', fail);
    child.stderr.on('data', data => console.error(data.toString('utf8').trimEnd()));
    const lines = createInterface({ input: child.stdout });
    lines.on('line', line => {
      if (line === 'ATMOSFERA_ERROR=storage') {
        return fail(new Error('Не удалось открыть хранилище CRM. Проверьте прежний файл базы, резервную копию и права записи.'));
      }
      const match = /^ATMOSFERA_PORT=(\d+)$/.exec(line);
      if (!match || port || stopping) return;
      port = Number(match[1]);
      if (!(port >= 1 && port <= 65535)) return fail(new Error('Неверный порт сервера CRM.'));
      void check();
    });
    child.once('close', code => {
      closed = true;
      resolveClosed();
      fail(new Error(`Сервер завершился при запуске (код ${code}). Проверьте .env, путь к базе и занятость порта.`));
      if (started && !stopping) onExit(code);
    });
  });

  function stop() {
    if (closed || stopping) return exited;
    stopping = true;
    clearTimeout(deadline);
    clearTimeout(retry);
    child.stdin.end('shutdown\n');
    // Uvicorn закрывает транзакции и потоки. Резервный выход касается только
    // дескриптора своего дочернего процесса, включая случай сбоя запуска.
    const timer = setTimeout(() => { if (!closed && child.pid) child.kill(); }, 30000);
    exited.then(() => clearTimeout(timer));
    return exited;
  }
  return { ready, stop };
}

module.exports = { health, readBuild, startBackend };
