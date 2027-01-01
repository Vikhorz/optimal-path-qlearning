import {copyFile, mkdir, readFile, readdir} from 'node:fs/promises';

const files = ['index.html', 'history.html', 'trials.csv'];
await mkdir('dist', {recursive: true});
for (const entry of await readdir('dist')) {
  if (!files.includes(entry)) throw new Error('Unexpected public file: ' + entry);
}
for (const file of files) {
  const content = await readFile(file, 'utf8');
  if (!content.trim() || content.includes('/*DATA*/')) {
    throw new Error('Regenerate ' + file + ' with benchmark.py');
  }
  await copyFile(file, 'dist/' + file);
}
