// The watchdog owns this Node process directly. EOF also closes an orphaned tunnel.
process.stdin.once('end', () => process.exit(0));
process.stdin.resume();
process.env.TUNNELMOLE_TELEMETRY = '0';
process.env.TUNNELMOLE_QUIET_MODE = '0';
await import('./node_modules/tunnelmole/dist/bin/tunnelmole.js');
