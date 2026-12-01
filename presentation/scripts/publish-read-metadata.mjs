import { mkdir, writeFile } from 'node:fs/promises';

const directory = new URL('../dist/openslide-readonly/', import.meta.url);

// The native viewer requests these read models even when its development
// server and editing controls are absent from the production deployment.
const responses = {
  'comments.json': { comments: [] },
  'design.json': { design: null, exists: false, warning: null },
};

await mkdir(directory, { recursive: true });
await Promise.all(Object.entries(responses).map(([file, response]) =>
  writeFile(new URL(file, directory), JSON.stringify(response) + '\n', 'utf8'),
));
