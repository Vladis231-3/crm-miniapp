'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const path = require('node:path');
const http = require('node:http');
const { once } = require('node:events');
const { startBackend } = require('../src/backend-process');

const build = { build: 'unit', version: '1.0', commit: 'test' };
const options = { build, executable: process.execPath, directory: __dirname, env: process.env, timeout: 5000 };

function launchServer(mode, onExit) {
  return startBackend({
    ...options, onExit,
    launch(cmd, args, opts) {
      return spawn(cmd, ['-e', `
        const server = require('node:http').createServer((req, res) => {
          res.end(JSON.stringify({
            message: 'ok', ...${JSON.stringify(build)},
            port: server.address().port, instance: process.env.ATMOSFERA_INSTANCE,
            ...(${JSON.stringify(mode)} === 'wrong' ? { build: 'old' } : {}),
          }));
          if (${JSON.stringify(mode)} === 'crash') setTimeout(() => process.exit(7), 150);
        });
        server.listen(0, '127.0.0.1', () => console.log('ATMOSFERA_PORT=' + server.address().port));
        process.stdin.once('data', () => server.close());
      `], opts);
    },
  });
}

test('reads the actual port and waits for its own server, then shuts down normally', async () => {
  const backend = launchServer('ok', () => assert.fail('unexpected crash'));
  try {
    assert.ok((await backend.ready) > 0);
  } finally {
    await Promise.all([backend.stop(), backend.stop()]);
  }
});

test('rejects a stale build on a responsive HTTP port', async () => {
  const backend = launchServer('wrong', () => assert.fail('unexpected crash'));
  try {
    await assert.rejects(backend.ready, /другой сервер/);
  } finally {
    await backend.stop();
  }
});

test('does not navigate on a missing executable', async () => {
  const backend = startBackend({ ...options, executable: path.join(__dirname, 'missing-executable') });
  await assert.rejects(backend.ready, /запустить/);
  await backend.stop();
});

test('reports unexpected shutdown after startup', async () => {
  let exit;
  const closed = new Promise(resolve => { exit = resolve; });
  const backend = launchServer('crash', exit);
  await backend.ready;
  assert.equal(await closed, 7);
  await backend.stop();
});

test('another listener cannot satisfy readiness when the child fails', async () => {
  const other = http.createServer((_, res) => res.end('ok'));
  other.listen(0, '127.0.0.1');
  await once(other, 'listening');
  try {
    const backend = startBackend({
      ...options,
      launch: (cmd, args, opts) => spawn(cmd, ['-e',
        `require('node:net').createServer().listen(${other.address().port},'127.0.0.1')`], opts),
    });
    await assert.rejects(backend.ready, /завершился/);
    await backend.stop();
    assert.ok(other.listening);
  } finally {
    other.close();
  }
});


test('shows a storage warning if SQLite does not match the previous installation', async () => {
  const backend = startBackend({
    ...options,
    launch(cmd, args, opts) {
      return spawn(cmd, ['-e', "console.log('ATMOSFERA_ERROR=storage'); process.exitCode = 1;"], opts);
    },
  });
  await assert.rejects(backend.ready, /прежний файл базы/);
  await backend.stop();
});
