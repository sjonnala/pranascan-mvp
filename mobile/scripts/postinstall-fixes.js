const fs = require('fs');
const path = require('path');

function patchExpoMessageSocket(projectRoot) {
  const targetPath = path.join(
    projectRoot,
    'node_modules',
    'expo',
    'src',
    'async-require',
    'messageSocket.native.ts'
  );

  if (!fs.existsSync(targetPath)) {
    return;
  }

  const original = fs.readFileSync(targetPath, 'utf8');

  if (original.includes('if (socket) {')) {
    return;
  }

  let patched = original.replace(
    'const socket: WebSocket = (() => {',
    'const socket: WebSocket | null = (() => {'
  );
  patched = patched.replace(
    "      throw new Error('Cannot create devtools websocket connections in embedded environments.');",
    '      return null;'
  );
  patched = patched.replace('  socket.onmessage = (message: { data: any }) => {', '  if (socket) {\n    socket.onmessage = (message: { data: any }) => {');
  patched = patched.replace('  };\n}', '    };\n  }\n}');

  if (patched === original) {
    throw new Error(`Unexpected Expo message socket source format: ${targetPath}`);
  }

  fs.writeFileSync(targetPath, patched);
  console.log(`Patched ${path.relative(projectRoot, targetPath)}`);
}

function main() {
  const projectRoot = path.resolve(__dirname, '..');
  patchExpoMessageSocket(projectRoot);
}

main();
