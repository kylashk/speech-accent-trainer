import {useEffect, useState} from 'react';

import {getProgress, ProgressRow} from './api';
import {dueIn} from './coach';

export function Progress() {
  const [rows, setRows] = useState<ProgressRow[] | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    getProgress()
      .then((progress) => setRows(progress.contrasts))
      .catch((e: unknown) => setError(e instanceof Error ? e.message : String(e)));
  }, []);

  if (error) return <p className="error">Could not load progress ({error}).</p>;
  if (!rows) return <p className="muted">Loading…</p>;

  const now = new Date();
  return (
    <article>
      <h1>Progress</h1>
      <p className="muted">
        Strength is the scheduler’s estimate, from your own grades, of the chance you would get a contrast right now.
      </p>
      <ul className="progress">
        {rows.map((row) => (
          <li key={row.key}>
            <p><strong>{row.name}</strong> <span className="muted">{row.example}</span></p>
            <div className="bar"><div style={{width: `${row.strength}%`}} /></div>
            <p className="muted">
              {row.state === 'new' ? 'New' : `${row.strength}% strength`} · due {dueIn(row.due, now)} · {row.reps} reps
            </p>
          </li>
        ))}
      </ul>
    </article>
  );
}
